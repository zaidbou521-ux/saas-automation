from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import User, GoogleConnection
from app.services import google_sheets
from app.config import settings

router = APIRouter(prefix="/api/integrations/google", tags=["google"])


@router.get("/connections")
def list_google_connections(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conns = db.query(GoogleConnection).filter(
        GoogleConnection.organization_id == current_user.organization_id
    ).all()
    return [
        {"id": c.id, "google_account_email": c.google_account_email, "created_at": c.created_at}
        for c in conns
    ]


@router.get("/connect")
def connect_google(current_user: User = Depends(get_current_user)):
    """يرجع رابط تسجيل الدخول لجوجل. الفرونت إند يوجّه المستخدم لهذا الرابط."""
    # state يحمل معرف المستخدم/المنظمة عشان نربط التوكن الراجع بالمنظمة الصحيحة
    state = current_user.organization_id
    url = google_sheets.build_authorization_url(state=state)
    return {"authorization_url": url}


@router.get("/callback")
async def google_callback(code: str, state: str, db: Session = Depends(get_db)):
    """Google يرجّع المستخدم لهذا الرابط بعد الموافقة."""
    try:
        tokens = await google_sheets.exchange_code_for_tokens(code)
    except Exception as e:
        raise HTTPException(400, f"فشل ربط حساب Google: {e}")

    conn = GoogleConnection(
        organization_id=state,
        access_token=tokens["access_token"],
        refresh_token=tokens.get("refresh_token", ""),
        token_expiry=datetime.utcnow() + timedelta(seconds=tokens.get("expires_in", 3600)),
    )
    db.add(conn)
    db.commit()

    return RedirectResponse(url=f"{settings.FRONTEND_URL}/dashboard/integrations?google=connected")
