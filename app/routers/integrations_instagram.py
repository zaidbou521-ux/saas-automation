from datetime import datetime, timedelta
import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import User, InstagramConnection
from app.services import instagram_publisher
from app.config import settings

router = APIRouter(prefix="/api/integrations/instagram", tags=["instagram"])

FB_OAUTH_URL = "https://www.facebook.com/dialog/oauth"
GRAPH_BASE = f"https://graph.facebook.com/{settings.GRAPH_API_VERSION}"


@router.get("/connections")
def list_instagram_connections(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conns = db.query(InstagramConnection).filter(
        InstagramConnection.organization_id == current_user.organization_id
    ).all()
    return [
        {"id": c.id, "ig_username": c.ig_username, "created_at": c.created_at}
        for c in conns
    ]


@router.get("/connect")
def connect_instagram(current_user: User = Depends(get_current_user)):
    """
    رابط ربط حساب Instagram Business عبر صفحة فيسبوك.
    يشترط أن يكون تطبيقك على Meta قد اجتاز App Review لصلاحيات النشر.
    """
    scopes = "instagram_basic,instagram_content_publish,pages_show_list,pages_read_engagement"
    url = (
        f"{FB_OAUTH_URL}?client_id={settings.META_APP_ID}"
        f"&redirect_uri={settings.META_REDIRECT_URI}"
        f"&state={current_user.organization_id}"
        f"&scope={scopes}"
    )
    return {"authorization_url": url}


@router.get("/callback")
async def instagram_callback(code: str, state: str, db: Session = Depends(get_db)):
    org_id = state
    async with httpx.AsyncClient() as client:
        # 1) استبدال code بـ short-lived user access token
        token_resp = await client.get(f"{GRAPH_BASE}/oauth/access_token", params={
            "client_id": settings.META_APP_ID,
            "client_secret": settings.META_APP_SECRET,
            "redirect_uri": settings.META_REDIRECT_URI,
            "code": code,
        })
        token_resp.raise_for_status()
        short_token = token_resp.json()["access_token"]

        # 2) تحويله إلى long-lived token
        long_lived = await instagram_publisher.exchange_short_lived_for_long_lived(short_token)
        user_token = long_lived["access_token"]

        # 3) جلب صفحات فيسبوك التابعة للمستخدم
        pages_resp = await client.get(f"{GRAPH_BASE}/me/accounts", params={"access_token": user_token})
        pages_resp.raise_for_status()
        pages = pages_resp.json().get("data", [])
        if not pages:
            raise HTTPException(400, "لا توجد صفحة فيسبوك مرتبطة بحساب Instagram Business")

        # لتبسيط الأمر، نأخذ أول صفحة (يمكن لاحقًا عرض قائمة للمستخدم يختار منها)
        page = pages[0]
        page_id = page["id"]
        page_token = page["access_token"]

        # 4) جلب معرّف حساب Instagram Business المرتبط بالصفحة
        ig_info = await instagram_publisher.get_ig_business_account(page_token, page_id)
        ig_account = ig_info.get("instagram_business_account")
        if not ig_account:
            raise HTTPException(400, "الصفحة المختارة غير مربوطة بحساب Instagram Business")

        ig_user_id = ig_account["id"]

        # 5) جلب اسم المستخدم على انستقرام
        ig_detail = await client.get(f"{GRAPH_BASE}/{ig_user_id}", params={
            "fields": "username", "access_token": page_token,
        })
        ig_username = ig_detail.json().get("username")

    conn = InstagramConnection(
        organization_id=org_id,
        ig_user_id=ig_user_id,
        ig_username=ig_username,
        page_id=page_id,
        long_lived_token=page_token,
        token_expiry=datetime.utcnow() + timedelta(seconds=long_lived.get("expires_in", 5184000)),
    )
    db.add(conn)
    db.commit()

    return RedirectResponse(url=f"{settings.FRONTEND_URL}/dashboard/integrations?instagram=connected")
