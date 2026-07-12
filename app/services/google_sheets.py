"""
خدمة التعامل مع Google Sheets API.
تستخدم OAuth2 (refresh token) الخاص بكل منظمة على حدة (multi-tenant).
"""
from datetime import datetime, timedelta
import httpx
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from sqlalchemy.orm import Session

from app.config import settings
from app.models import GoogleConnection


GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly",
          "https://www.googleapis.com/auth/spreadsheets"]


def build_authorization_url(state: str) -> str:
    """رابط تسجيل دخول Google الذي يوجَّه إليه العميل لربط شيتاته."""
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    query = "&".join(f"{k}={httpx.QueryParams({k: v})[k]}" for k, v in params.items())
    return f"{GOOGLE_AUTH_URL}?{query}"


async def exchange_code_for_tokens(code: str) -> dict:
    """يستبدل authorization code بـ access/refresh tokens."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(GOOGLE_TOKEN_URL, data={
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        })
        resp.raise_for_status()
        return resp.json()


async def refresh_access_token(refresh_token: str) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(GOOGLE_TOKEN_URL, data={
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        })
        resp.raise_for_status()
        return resp.json()


async def get_valid_credentials(db: Session, conn: GoogleConnection) -> Credentials:
    """يجدد access_token تلقائيًا إذا انتهت صلاحيته."""
    if conn.token_expiry and conn.token_expiry > datetime.utcnow() + timedelta(minutes=2):
        access_token = conn.access_token
    else:
        data = await refresh_access_token(conn.refresh_token)
        access_token = data["access_token"]
        conn.access_token = access_token
        conn.token_expiry = datetime.utcnow() + timedelta(seconds=data.get("expires_in", 3600))
        db.commit()

    return Credentials(token=access_token)


def _col_to_index(col_letter: str) -> int:
    """A -> 0, B -> 1 ..."""
    result = 0
    for ch in col_letter.upper():
        result = result * 26 + (ord(ch) - ord("A") + 1)
    return result - 1


async def fetch_new_rows(db: Session, conn: GoogleConnection, spreadsheet_id: str,
                          sheet_name: str, idea_col: str, status_col: str,
                          last_processed_row: int):
    """يجلب الصفوف الجديدة (التي لم تتم معالجتها) من الشيت."""
    creds = await get_valid_credentials(db, conn)
    service = build("sheets", "v4", credentials=creds)

    range_ = f"{sheet_name}!A:Z"
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id, range=range_
    ).execute()
    rows = result.get("values", [])

    idea_idx = _col_to_index(idea_col)
    status_idx = _col_to_index(status_col)

    new_rows = []
    for i, row in enumerate(rows, start=1):  # 1-indexed كما في الشيت
        if i <= last_processed_row:
            continue
        idea_text = row[idea_idx] if len(row) > idea_idx else ""
        status_val = row[status_idx] if len(row) > status_idx else ""
        if idea_text.strip() and not status_val.strip():
            new_rows.append({"row_number": i, "idea_text": idea_text.strip()})
    return new_rows


async def write_status(db: Session, conn: GoogleConnection, spreadsheet_id: str,
                        sheet_name: str, row_number: int, status_col: str,
                        link_col: str, status_text: str, link: str = ""):
    """يكتب حالة المعالجة ورابط المنشور بعد النشر."""
    creds = await get_valid_credentials(db, conn)
    service = build("sheets", "v4", credentials=creds)

    updates = [
        {"range": f"{sheet_name}!{status_col}{row_number}", "values": [[status_text]]},
    ]
    if link:
        updates.append({"range": f"{sheet_name}!{link_col}{row_number}", "values": [[link]]})

    service.spreadsheets().values().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body={"valueInputOption": "RAW", "data": updates}
    ).execute()
