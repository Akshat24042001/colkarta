from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User, Company
from ..schemas import UserCreate, UserOut, UserUpdate
from ..security import get_password_hash
from ..deps import require_roles, get_current_user

router = APIRouter()


@router.post("/", response_model=UserOut)
def create_user(payload: UserCreate, db: Session = Depends(get_db), admin=Depends(require_roles("MASTER", "COMPANY_ADMIN"))):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    company_id = payload.company_id
    if admin.role == "COMPANY_ADMIN":
        company_id = admin.company_id
    elif admin.role == "MASTER":
        if payload.company_id is None and payload.role != "MASTER":
            raise HTTPException(status_code=400, detail="company_id required for non-master user")

    if company_id is not None:
        company = db.get(Company, company_id)
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")

    role = payload.role or ("USER" if admin.role == "COMPANY_ADMIN" else "USER")
    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
        role=role,
        company_id=company_id,
        phone=payload.phone,
        job_title=payload.job_title,
        address_line1=payload.address_line1,
        address_line2=payload.address_line2,
        city=payload.city,
        state=payload.state,
        postal_code=payload.postal_code,
        country=payload.country,
        profile_image_url=payload.profile_image_url,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/me", response_model=UserOut)
def get_me(current=Depends(get_current_user)):
    return current


@router.put("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return current

    if "email" in data and data["email"] != current.email:
        existing = db.query(User).filter(User.email == data["email"], User.id != current.id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already in use")

    for field, value in data.items():
        setattr(current, field, value)

    db.add(current)
    db.commit()
    db.refresh(current)
    return current


@router.get("/", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), admin=Depends(require_roles("MASTER", "COMPANY_ADMIN"))):
    q = db.query(User)
    if admin.role == "COMPANY_ADMIN":
        q = q.filter(User.company_id == admin.company_id)
    return q.all()
