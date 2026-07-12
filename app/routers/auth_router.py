from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Organization, User, UserRole
from app.schemas import OrgSignup, LoginRequest, TokenResponse
from app.auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org = db.query(Organization).filter(Organization.id == current_user.organization_id).first()
    return {
        "email": current_user.email,
        "role": current_user.role,
        "organization_name": org.name if org else None,
    }


@router.post("/signup", response_model=TokenResponse)
def signup(payload: OrgSignup, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(400, "البريد الإلكتروني مستخدم مسبقًا")

    org = Organization(name=payload.organization_name)
    db.add(org)
    db.flush()  # للحصول على org.id قبل الـ commit

    user = User(
        organization_id=org.id,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=UserRole.OWNER,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.id, "org_id": org.id})
    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(401, "بيانات الدخول غير صحيحة")

    token = create_access_token({"sub": user.id, "org_id": user.organization_id})
    return TokenResponse(access_token=token)
