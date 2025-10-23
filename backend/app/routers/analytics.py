from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Company, User, Template, GeneratedAsset, CreditTransaction
from ..schemas import AnalyticsSummary
from ..deps import require_roles

router = APIRouter()


@router.get("/summary", response_model=AnalyticsSummary)
def summary(db: Session = Depends(get_db), admin=Depends(require_roles("MASTER", "COMPANY_ADMIN"))):
    if admin.role == "MASTER":
        templates_count = db.query(Template).count()
        generated_count = db.query(GeneratedAsset).count()
        # Sum absolute value of negative credit transactions
        credits_used = -sum(x.amount for x in db.query(CreditTransaction).filter(CreditTransaction.amount < 0).all())
        users_count = db.query(User).count()
        companies_count = db.query(Company).count()
        return AnalyticsSummary(
            templates_count=templates_count,
            generated_count=generated_count,
            credits_used=credits_used,
            users_count=users_count,
            companies_count=companies_count,
            timestamp=datetime.utcnow(),
        )
    else:
        templates_count = db.query(Template).filter(Template.company_id == admin.company_id).count()
        generated_count = db.query(GeneratedAsset).filter(GeneratedAsset.company_id == admin.company_id).count()
        credits_used = -sum(x.amount for x in db.query(CreditTransaction).filter(CreditTransaction.company_id == admin.company_id, CreditTransaction.amount < 0).all())
        return AnalyticsSummary(
            templates_count=templates_count,
            generated_count=generated_count,
            credits_used=credits_used,
            timestamp=datetime.utcnow(),
        )
