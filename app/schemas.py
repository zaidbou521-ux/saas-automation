from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class OrgSignup(BaseModel):
    organization_name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AutomationCreate(BaseModel):
    google_connection_id: str
    instagram_connection_id: str
    spreadsheet_id: str
    sheet_name: str = "Sheet1"
    idea_column: str = "A"
    status_column: str = "B"
    link_column: str = "C"
    brand_voice_prompt: Optional[str] = None


class AutomationOut(BaseModel):
    id: str
    spreadsheet_id: str
    sheet_name: str
    is_active: bool
    last_processed_row: int
    created_at: datetime

    class Config:
        from_attributes = True


class PostOut(BaseModel):
    id: str
    source_row_number: int
    idea_text: str
    generated_caption: Optional[str]
    generated_image_url: Optional[str]
    instagram_permalink: Optional[str]
    status: str
    error_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
