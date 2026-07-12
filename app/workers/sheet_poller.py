"""
هذا هو "المحرّك" الفعلي للمنصة: يعمل بشكل دوري (كل SHEET_POLL_INTERVAL_SECONDS)
لكل أتمتة نشِطة، يقرأ الصفوف الجديدة من Google Sheet، يولّد الكابشن + الصورة
بالذكاء الاصطناعي، ينشر على Instagram، ثم يكتب النتيجة رجوعًا في الشيت.
"""
import asyncio
import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Automation, Post, PostStatus
from app.services import google_sheets, ai_content, ai_image, instagram_publisher
from app.config import settings

logger = logging.getLogger("sheet_poller")


async def process_automation(db: Session, automation: Automation):
    conn = automation.google_connection
    ig_conn = automation.instagram_connection

    try:
        new_rows = await google_sheets.fetch_new_rows(
            db, conn, automation.spreadsheet_id, automation.sheet_name,
            automation.idea_column, automation.status_column,
            automation.last_processed_row,
        )
    except Exception as e:
        logger.error(f"[{automation.id}] فشل قراءة الشيت: {e}")
        return

    if not new_rows:
        return

    for row in new_rows:
        post = Post(
            automation_id=automation.id,
            source_row_number=row["row_number"],
            idea_text=row["idea_text"],
            status=PostStatus.GENERATING,
        )
        db.add(post)
        db.commit()
        db.refresh(post)

        try:
            # 1) توليد الكابشن بالذكاء الاصطناعي
            caption = ai_content.generate_caption(row["idea_text"], automation.brand_voice_prompt)

            # 2) توليد وصف بصري ثم الصورة نفسها
            image_prompt = ai_content.generate_image_prompt(row["idea_text"])
            image_url = await ai_image.generate_poster_image(image_prompt)

            post.generated_caption = caption
            post.generated_image_url = image_url
            db.commit()

            # 3) النشر الفعلي على Instagram
            result = await instagram_publisher.publish_image_post(ig_conn, image_url, caption)

            post.instagram_post_id = result["id"]
            post.instagram_permalink = result["permalink"]
            post.status = PostStatus.PUBLISHED
            post.published_at = datetime.utcnow()
            db.commit()

            # 4) تحديث الشيت بحالة "تم النشر" + الرابط
            await google_sheets.write_status(
                db, conn, automation.spreadsheet_id, automation.sheet_name,
                row["row_number"], automation.status_column, automation.link_column,
                "Posted ✅", result["permalink"],
            )

        except Exception as e:
            logger.error(f"[{automation.id}] فشل معالجة الصف {row['row_number']}: {e}")
            post.status = PostStatus.FAILED
            post.error_message = str(e)
            db.commit()
            try:
                await google_sheets.write_status(
                    db, conn, automation.spreadsheet_id, automation.sheet_name,
                    row["row_number"], automation.status_column, automation.link_column,
                    f"Failed ❌: {e}",
                )
            except Exception:
                pass

        automation.last_processed_row = row["row_number"]
        db.commit()


async def poll_all_active_automations():
    db = SessionLocal()
    try:
        automations = db.query(Automation).filter(Automation.is_active == True).all()
        for automation in automations:
            await process_automation(db, automation)
    finally:
        db.close()


def start_scheduler():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        poll_all_active_automations,
        "interval",
        seconds=settings.SHEET_POLL_INTERVAL_SECONDS,
        id="sheet_poller",
        max_instances=1,
    )
    scheduler.start()
    return scheduler
