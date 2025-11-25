from fastapi import APIRouter, Depends
import os
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Company, User
from ..security import get_password_hash

router = APIRouter()


@router.post("/bootstrap")
def bootstrap(db: Session = Depends(get_db)):
    # Create a master admin if not exists
    master = db.query(User).filter(User.role == "MASTER").first()
    if not master:
        master = User(email="master@colkarta.local", full_name="Master Admin", hashed_password=get_password_hash("master123"), role="MASTER")
        db.add(master)

    # Create a demo company and admin
    company = db.query(Company).filter(Company.name == "DemoCo").first()
    if not company:
        company = Company(name="DemoCo", credits_balance=10)
        db.add(company)
        db.flush()
        admin = User(
            email="admin@democo.local",
            full_name="Demo Admin",
            hashed_password=get_password_hash("admin123"),
            role="COMPANY_ADMIN",
            company_id=company.id,
            phone="+1-555-0101",
            job_title="Head of Ops",
            address_line1="123 Demo Park",
            city="Bengaluru",
            state="KA",
            postal_code="560001",
            country="India",
            profile_image_url="https://avatars.githubusercontent.com/u/9919?s=200&v=4",
        )
        user = User(
            email="user@democo.local",
            full_name="Demo User",
            hashed_password=get_password_hash("user123"),
            role="USER",
            company_id=company.id,
            user_credits_balance=3,
            phone="+1-555-0123",
            job_title="Growth Associate",
            address_line1="45 Startup Lane",
            city="Bengaluru",
            state="KA",
            postal_code="560001",
            country="India",
        )
        db.add_all([admin, user])

    db.commit()
    return {
        "master": {"email": "master@colkarta.local", "password": "master123"},
        "company_admin": {"email": "admin@democo.local", "password": "admin123"},
        "user": {"email": "user@democo.local", "password": "user123"},
        "note": "Use /auth/token to login with OAuth2 password flow",
    }


@router.post("/sample-image")
def create_sample_image(company_id: int, db: Session = Depends(get_db)):
    from ..models import Template

    # Create a simple sample poster image with brand area
    width, height = 1024, 576
    img = Image.new("RGB", (width, height), color=(245, 247, 250))
    draw = ImageDraw.Draw(img)
    title_font = None
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if os.path.exists(p):
            try:
                title_font = ImageFont.truetype(p, 54)
                break
            except Exception:
                pass
    if title_font is None:
        title_font = ImageFont.load_default()

    draw.rectangle([(0, 0), (width, 90)], fill=(31, 41, 55))
    draw.text((24, 20), "Demo Campaign", fill=(255, 255, 255), font=title_font)
    draw.rectangle([(40, 140), (984, 520)], outline=(17, 24, 39), width=3)
    guide_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else ImageFont.load_default()
    draw.text((60, 160), "{first_name}", fill=(31, 41, 55), font=guide_font)
    draw.text((60, 210), "{mobile_1}", fill=(31, 41, 55), font=guide_font)

    # Ensure storage directories
    storage_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "storage"))
    company_dir = os.path.join(storage_root, f"company_{company_id}")
    templates_dir = os.path.join(company_dir, "templates")
    thumbs_dir = os.path.join(company_dir, "thumbs")
    os.makedirs(templates_dir, exist_ok=True)
    os.makedirs(thumbs_dir, exist_ok=True)

    sample_path = os.path.join(templates_dir, "sample_poster.jpg")
    img.save(sample_path, format="JPEG", quality=90)

    thumb = img.copy()
    thumb.thumbnail((512, 512))
    thumb_path = os.path.join(thumbs_dir, "sample_poster_thumb.jpg")
    thumb.save(thumb_path, format="JPEG", quality=85)

    metadata = {
        "placements": [
            {"variable": "first_name", "x": 60, "y": 300, "font_size": 48, "color": "#111827", "fallback": "Your Name"},
            {"variable": "mobile_1", "x": 60, "y": 360, "font_size": 36, "color": "#111827", "fallback": "+91-00000-00000"},
        ]
    }

    tpl = Template(
        company_id=company_id,
        name="Sample Poster",
        type="image",
        file_path=os.path.relpath(sample_path, start=storage_root),
        thumbnail_path=os.path.relpath(thumb_path, start=storage_root),
        tags="demo,poster",
        metadata_json=__import__("json").dumps(metadata),
    )
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return {"template_id": tpl.id, "file": f"/files/{tpl.file_path}", "thumb": f"/files/{tpl.thumbnail_path}"}
