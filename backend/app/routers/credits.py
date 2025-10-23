from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Company, User, CreditTransaction
from ..schemas import CreditPurchaseRequest, CreditAdjustmentRequest
from ..deps import require_roles

router = APIRouter()


@router.post("/purchase")
def purchase_credits(payload: CreditPurchaseRequest, db: Session = Depends(get_db), admin=Depends(require_roles("MASTER", "COMPANY_ADMIN"))):
    if payload.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    company_id = payload.company_id
    if admin.role == "COMPANY_ADMIN":
        company_id = admin.company_id
    if company_id is None:
        raise HTTPException(status_code=400, detail="company_id required")

    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    company.credits_balance += payload.amount
    tx = CreditTransaction(company_id=company.id, user_id=None, amount=payload.amount, type="purchase", reference="mock:razorpay:success")
    db.add(tx)
    db.commit()
    return {"company_id": company.id, "new_balance": company.credits_balance}


@router.post("/allocate/{user_id}")
def allocate_user_credits(user_id: int, payload: CreditAdjustmentRequest, db: Session = Depends(get_db), admin=Depends(require_roles("MASTER", "COMPANY_ADMIN"))):
    if payload.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if admin.role == "COMPANY_ADMIN" and user.company_id != admin.company_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    company = db.get(Company, user.company_id)
    if company.credits_balance < payload.amount:
        raise HTTPException(status_code=400, detail="Insufficient company credits")

    company.credits_balance -= payload.amount
    user.user_credits_balance += payload.amount

    db.add(CreditTransaction(company_id=company.id, user_id=user.id, amount=-payload.amount, type="allocation", reference="allocation_to_user"))
    db.add(CreditTransaction(company_id=company.id, user_id=user.id, amount=payload.amount, type="user_balance_increase", reference="allocation_to_user"))
    db.commit()
    return {"user_id": user.id, "user_balance": user.user_credits_balance, "company_balance": company.credits_balance}
