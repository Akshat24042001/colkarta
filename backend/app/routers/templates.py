import json
import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from PIL import Image

from ..database import get_db
from ..models import Template
from ..schemas import TemplateCreate, TemplateOut
from ..deps import require_roles, require_company_member

STORAGE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "storage"))
os.makedirs(STORAGE_ROOT, exist_ok=True)

router = APIRouter()


@router.post("/upload", response_model=TemplateOut)
def upload_template(
    name: str = Form(...),
    tags: Optional[str] = Form(None),
    metadata_json: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user=Depends(require_roles("MASTER", "COMPANY_ADMIN")),
):
    if file.content_type not in {"image/png", "image/jpeg", "image/webp"}:
        raise HTTPException(status_code=400, detail="Only image templates supported in prototype")

    company_id = user.company_id if user.role == "COMPANY_ADMIN" else None
    if user.role == "MASTER":
        raise HTTPException(status_code=400, detail="Master must select a company via /dev/bootstrap or act as company admin")

    company_dir = os.path.join(STORAGE_ROOT, f"company_{company_id}")
    templates_dir = os.path.join(company_dir, "templates")
    thumbs_dir = os.path.join(company_dir, "thumbs")
    os.makedirs(templates_dir, exist_ok=True)
    os.makedirs(thumbs_dir, exist_ok=True)

    base_name = os.path.splitext(file.filename)[0]
    ext = os.path.splitext(file.filename)[1].lower()
    safe_name = base_name.replace(" ", "_")

    dest_path = os.path.join(templates_dir, f"{safe_name}{ext}")
    with open(dest_path, "wb") as out:
        out.write(file.file.read())

    # Create thumbnail
    thumb_path = os.path.join(thumbs_dir, f"{safe_name}_thumb.jpg")
    try:
        im = Image.open(dest_path)
        im.thumbnail((512, 512))
        im.convert("RGB").save(thumb_path, format="JPEG", quality=85)
    except Exception:
        thumb_path = None

    tpl = Template(
        company_id=company_id,
        name=name,
        type="image",
        file_path=os.path.relpath(dest_path, start=STORAGE_ROOT),
        thumbnail_path=os.path.relpath(thumb_path, start=STORAGE_ROOT) if thumb_path else None,
        tags=tags,
        metadata_json=metadata_json,
    )
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


@router.get("/", response_model=List[TemplateOut])
def list_templates(db: Session = Depends(get_db), user=Depends(require_company_member)):
    q = db.query(Template)
    if user.role != "MASTER":
        q = q.filter(Template.company_id == user.company_id)
    return q.order_by(Template.created_at.desc()).all()
