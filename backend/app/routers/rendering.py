import json
import os
from datetime import datetime
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from PIL import Image, ImageDraw, ImageFont

from ..database import get_db
from ..models import Template, GeneratedAsset, User, Company, CreditTransaction
from ..schemas import RenderRequest
from ..deps import get_current_user, require_company_member

STORAGE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "storage"))
os.makedirs(STORAGE_ROOT, exist_ok=True)

router = APIRouter()


FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _load_font(size: int = 36):
    for p in FONT_PATHS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _apply_variables(img: Image.Image, variables: Dict[str, Any], metadata_json: str | None) -> Image.Image:
    draw = ImageDraw.Draw(img)
    font = _load_font(40)

    if metadata_json:
        try:
            meta = json.loads(metadata_json)
            placements = meta.get("placements", [])
            for p in placements:
                vname = p.get("variable")
                x = int(p.get("x", 50))
                y = int(p.get("y", 50))
                size = int(p.get("font_size", 40))
                color = p.get("color", "#000000")
                text = str(variables.get(vname, p.get("fallback", "")))
                font = _load_font(size)
                draw.text((x, y), text, font=font, fill=color)
        except Exception:
            # fallback simple
            pass
    else:
        # Simple default: write first_name and mobile_1 if present
        text_lines = []
        if variables.get("first_name"):
            text_lines.append(str(variables.get("first_name")))
        if variables.get("mobile_1"):
            text_lines.append(str(variables.get("mobile_1")))
        text = "\n".join(text_lines) if text_lines else "Preview"
        draw.text((50, 50), text, font=font, fill="#000000")

    return img


@router.post("/{template_id}/preview")
def preview_image(template_id: int, payload: RenderRequest, db: Session = Depends(get_db), user=Depends(require_company_member)):
    tpl = db.get(Template, template_id)
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    if user.role != "MASTER" and tpl.company_id != user.company_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    src_path = os.path.join(STORAGE_ROOT, tpl.file_path)
    if not os.path.exists(src_path):
        raise HTTPException(status_code=404, detail="Template file missing")

    im = Image.open(src_path).convert("RGBA")
    im = _apply_variables(im, payload.variables, tpl.metadata_json)

    # Save a temporary preview artifact
    company_dir = os.path.join(STORAGE_ROOT, f"company_{tpl.company_id}")
    previews_dir = os.path.join(company_dir, "previews")
    os.makedirs(previews_dir, exist_ok=True)
    out_path = os.path.join(previews_dir, f"preview_{template_id}_{int(datetime.utcnow().timestamp())}.png")
    im.convert("RGB").save(out_path, format="PNG")

    rel = os.path.relpath(out_path, start=STORAGE_ROOT)
    return {"preview_url": f"/files/{rel}"}


@router.post("/{template_id}/generate")
def generate_image(template_id: int, payload: RenderRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    tpl = db.get(Template, template_id)
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    if user.role != "MASTER" and tpl.company_id != user.company_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Credit cost: 1 per image in prototype
    credit_cost = 1

    # Deduct credits from user first, then company
    company = db.get(Company, tpl.company_id)
    if user.user_credits_balance >= credit_cost:
        user.user_credits_balance -= credit_cost
        tx = CreditTransaction(company_id=company.id, user_id=user.id, amount=-credit_cost, type="deduction", reference=f"template:{template_id}")
        db.add(tx)
    elif company.credits_balance >= credit_cost:
        company.credits_balance -= credit_cost
        tx = CreditTransaction(company_id=company.id, user_id=user.id, amount=-credit_cost, type="deduction", reference=f"template:{template_id}")
        db.add(tx)
    else:
        raise HTTPException(status_code=402, detail="Insufficient credits")

    src_path = os.path.join(STORAGE_ROOT, tpl.file_path)
    im = Image.open(src_path).convert("RGBA")
    im = _apply_variables(im, payload.variables, tpl.metadata_json)

    company_dir = os.path.join(STORAGE_ROOT, f"company_{tpl.company_id}")
    outputs_dir = os.path.join(company_dir, "outputs")
    os.makedirs(outputs_dir, exist_ok=True)
    out_path = os.path.join(outputs_dir, f"gen_{template_id}_{int(datetime.utcnow().timestamp())}.jpg")
    im.convert("RGB").save(out_path, format="JPEG", quality=92)

    ga = GeneratedAsset(
        user_id=user.id,
        company_id=tpl.company_id,
        template_id=template_id,
        variables_json=json.dumps(payload.variables),
        output_path=os.path.relpath(out_path, start=STORAGE_ROOT),
        credit_cost=credit_cost,
        status="completed",
    )
    db.add(ga)
    db.commit()

    return {"download_url": f"/files/{ga.output_path}", "asset_id": ga.id}
