from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import User, Automation, Post, GoogleConnection, InstagramConnection
from app.schemas import AutomationCreate, AutomationOut, PostOut
from app.workers.sheet_poller import process_automation

router = APIRouter(prefix="/api/automations", tags=["automations"])


@router.get("/summary")
def dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    automations = db.query(Automation).filter(Automation.organization_id == current_user.organization_id).all()
    automation_ids = [a.id for a in automations]

    all_posts = db.query(Post).filter(Post.automation_id.in_(automation_ids)).all() if automation_ids else []

    return {
        "automations_total": len(automations),
        "automations_active": sum(1 for a in automations if a.is_active),
        "posts_total": len(all_posts),
        "posts_published": sum(1 for p in all_posts if p.status == "published"),
        "posts_pending": sum(1 for p in all_posts if p.status in ("pending", "generating")),
        "posts_failed": sum(1 for p in all_posts if p.status == "failed"),
        "recent_posts": [
            {
                "id": p.id,
                "idea_text": p.idea_text,
                "status": p.status,
                "instagram_permalink": p.instagram_permalink,
                "created_at": p.created_at,
            }
            for p in sorted(all_posts, key=lambda x: x.created_at, reverse=True)[:8]
        ],
    }


@router.post("", response_model=AutomationOut)
def create_automation(payload: AutomationCreate, current_user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    # تأكد أن الاتصالات تعود لنفس المنظمة (عزل بين المستأجرين)
    g_conn = db.query(GoogleConnection).filter(
        GoogleConnection.id == payload.google_connection_id,
        GoogleConnection.organization_id == current_user.organization_id,
    ).first()
    ig_conn = db.query(InstagramConnection).filter(
        InstagramConnection.id == payload.instagram_connection_id,
        InstagramConnection.organization_id == current_user.organization_id,
    ).first()
    if not g_conn or not ig_conn:
        raise HTTPException(404, "الحساب المرتبط غير موجود لهذه المنظمة")

    automation = Automation(
        organization_id=current_user.organization_id,
        google_connection_id=g_conn.id,
        instagram_connection_id=ig_conn.id,
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        idea_column=payload.idea_column,
        status_column=payload.status_column,
        link_column=payload.link_column,
        brand_voice_prompt=payload.brand_voice_prompt or "اكتب بأسلوب احترافي وجذاب مناسب لمنصات التواصل الاجتماعي.",
        last_processed_row=1,  # نتجاوز صف العناوين
    )
    db.add(automation)
    db.commit()
    db.refresh(automation)
    return automation


@router.get("", response_model=List[AutomationOut])
def list_automations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Automation).filter(Automation.organization_id == current_user.organization_id).all()


@router.post("/{automation_id}/run-now")
async def run_now(automation_id: str, current_user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    """تشغيل فوري بدل انتظار الدورة التالية للمراقبة — مفيد للاختبار."""
    automation = db.query(Automation).filter(
        Automation.id == automation_id,
        Automation.organization_id == current_user.organization_id,
    ).first()
    if not automation:
        raise HTTPException(404, "الأتمتة غير موجودة")

    await process_automation(db, automation)
    return {"status": "تم التنفيذ"}


@router.get("/{automation_id}/posts", response_model=List[PostOut])
def list_posts(automation_id: str, current_user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    automation = db.query(Automation).filter(
        Automation.id == automation_id,
        Automation.organization_id == current_user.organization_id,
    ).first()
    if not automation:
        raise HTTPException(404, "الأتمتة غير موجودة")

    return db.query(Post).filter(Post.automation_id == automation_id).order_by(Post.created_at.desc()).all()


@router.patch("/{automation_id}/toggle")
def toggle_automation(automation_id: str, current_user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    automation = db.query(Automation).filter(
        Automation.id == automation_id,
        Automation.organization_id == current_user.organization_id,
    ).first()
    if not automation:
        raise HTTPException(404, "الأتمتة غير موجودة")

    automation.is_active = not automation.is_active
    db.commit()
    return {"is_active": automation.is_active}
