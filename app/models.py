import uuid
import enum
from datetime import datetime
from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text, Boolean, Integer, Enum
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class Organization(Base):
    """كل عميل SaaS = منظمة مستقلة (Tenant)."""
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="organization", cascade="all, delete-orphan")
    google_connections = relationship("GoogleConnection", back_populates="organization", cascade="all, delete-orphan")
    instagram_connections = relationship("InstagramConnection", back_populates="organization", cascade="all, delete-orphan")
    automations = relationship("Automation", back_populates="organization", cascade="all, delete-orphan")


class UserRole(str, enum.Enum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    organization_id = Column(UUID(as_uuid=False), ForeignKey("organizations.id"), nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.OWNER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="users")


class GoogleConnection(Base):
    """اتصال حساب Google (Sheets) الخاص بمنظمة معيّنة."""
    __tablename__ = "google_connections"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    organization_id = Column(UUID(as_uuid=False), ForeignKey("organizations.id"), nullable=False)
    google_account_email = Column(String, nullable=True)
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text, nullable=False)
    token_expiry = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="google_connections")


class InstagramConnection(Base):
    """اتصال حساب Instagram Business عبر Meta Graph API."""
    __tablename__ = "instagram_connections"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    organization_id = Column(UUID(as_uuid=False), ForeignKey("organizations.id"), nullable=False)
    ig_user_id = Column(String, nullable=False)          # Instagram Business Account ID
    ig_username = Column(String, nullable=True)
    page_id = Column(String, nullable=False)              # صفحة فيسبوك المرتبطة (مطلوبة من Meta)
    long_lived_token = Column(Text, nullable=False)
    token_expiry = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="instagram_connections")


class Automation(Base):
    """أتمتة واحدة: تربط شيت جوجل معيّن + حساب انستقرام + إعدادات AI."""
    __tablename__ = "automations"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    organization_id = Column(UUID(as_uuid=False), ForeignKey("organizations.id"), nullable=False)
    google_connection_id = Column(UUID(as_uuid=False), ForeignKey("google_connections.id"), nullable=False)
    instagram_connection_id = Column(UUID(as_uuid=False), ForeignKey("instagram_connections.id"), nullable=False)

    spreadsheet_id = Column(String, nullable=False)
    sheet_name = Column(String, default="Sheet1")
    # عمود يحتوي الفكرة/النص الخام الذي يكتبه المستخدم في الشيت
    idea_column = Column(String, default="A")
    # عمود حالة المعالجة (يُكتب فيه Posted/Failed تلقائيًا)
    status_column = Column(String, default="B")
    # عمود رابط المنشور بعد النشر
    link_column = Column(String, default="C")

    brand_voice_prompt = Column(Text, default="اكتب بأسلوب احترافي وجذاب مناسب لمنصات التواصل الاجتماعي.")
    is_active = Column(Boolean, default=True)
    last_processed_row = Column(Integer, default=1)  # الصف 1 = العناوين
    created_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="automations")
    posts = relationship("Post", back_populates="automation", cascade="all, delete-orphan")
    google_connection = relationship("GoogleConnection")
    instagram_connection = relationship("InstagramConnection")


class PostStatus(str, enum.Enum):
    PENDING = "pending"
    GENERATING = "generating"
    PUBLISHED = "published"
    FAILED = "failed"


class Post(Base):
    """سجل كل منشور تم إنشاؤه/نشره من صف في الشيت."""
    __tablename__ = "posts"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    automation_id = Column(UUID(as_uuid=False), ForeignKey("automations.id"), nullable=False)
    source_row_number = Column(Integer, nullable=False)
    idea_text = Column(Text, nullable=False)
    generated_caption = Column(Text, nullable=True)
    generated_image_url = Column(Text, nullable=True)
    instagram_post_id = Column(String, nullable=True)
    instagram_permalink = Column(String, nullable=True)
    status = Column(Enum(PostStatus), default=PostStatus.PENDING)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    published_at = Column(DateTime, nullable=True)

    automation = relationship("Automation", back_populates="posts")
