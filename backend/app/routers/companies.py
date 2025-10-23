from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import Company
from ..schemas import CompanyCreate, CompanyOut
from ..deps import require_roles

router = APIRouter()


@router.post("/", response_model=CompanyOut)
def create_company(payload: CompanyCreate, db: Session = Depends(get_db), user=Depends(require_roles("MASTER"))):
    existing = db.query(Company).filter(Company.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Company already exists")
    company = Company(name=payload.name)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@router.get("/", response_model=List[CompanyOut])
def list_companies(db: Session = Depends(get_db), user=Depends(require_roles("MASTER"))):
    return db.query(Company).order_by(Company.created_at.desc()).all()
