from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: int
    role: str
    company_id: Optional[int]
    exp: Optional[int] = None


class CompanyCreate(BaseModel):
    name: str


class CompanyOut(BaseModel):
    id: int
    name: str
    credits_balance: int

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: Optional[str] = None
    company_id: Optional[int] = None
    phone: Optional[str] = None
    job_title: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    profile_image_url: Optional[str] = None


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    job_title: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    profile_image_url: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    role: str
    company_id: Optional[int]
    company: Optional[CompanyOut] = None
    phone: Optional[str]
    job_title: Optional[str]
    address_line1: Optional[str]
    address_line2: Optional[str]
    city: Optional[str]
    state: Optional[str]
    postal_code: Optional[str]
    country: Optional[str]
    profile_image_url: Optional[str]
    user_credits_balance: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TemplateCreate(BaseModel):
    name: str
    type: str = "image"
    tags: Optional[str] = None
    metadata_json: Optional[str] = None  # raw JSON string


class TemplateOut(BaseModel):
    id: int
    name: str
    type: str
    file_path: str
    thumbnail_path: Optional[str]
    tags: Optional[str]
    metadata_json: Optional[str]
    is_active: bool

    class Config:
        from_attributes = True


class RenderRequest(BaseModel):
    variables: Dict[str, Any]


class CreditPurchaseRequest(BaseModel):
    company_id: Optional[int] = None
    amount: int


class CreditAdjustmentRequest(BaseModel):
    amount: int


class AnalyticsSummary(BaseModel):
    templates_count: int
    generated_count: int
    credits_used: int
    users_count: Optional[int] = None
    companies_count: Optional[int] = None
    timestamp: datetime
