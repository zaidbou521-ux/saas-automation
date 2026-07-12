from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.database import Base, engine
from app.config import settings
from app.routers import auth_router, integrations_google, integrations_instagram, automations_router
from app.workers.sheet_poller import start_scheduler

app = FastAPI(title="Automation SaaS - AI to Instagram")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("app/static/generated", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth_router.router)
app.include_router(integrations_google.router)
app.include_router(integrations_instagram.router)
app.include_router(automations_router.router)


@app.on_event("startup")
def on_startup():
    # إنشاء الجداول (في الإنتاج استخدم Alembic migrations بدلاً من هذا)
    Base.metadata.create_all(bind=engine)
    # تشغيل المراقب الخلفي الذي يفحص الشيتات وينشر تلقائيًا
    start_scheduler()


@app.get("/health")
def health():
    return {"status": "ok"}
