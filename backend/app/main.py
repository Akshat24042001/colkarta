from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles
import os
from sqlalchemy import inspect, text

from .database import engine, Base
from .routers import auth as auth_router
from .routers import companies as companies_router
from .routers import users as users_router
from .routers import templates as templates_router
from .routers import rendering as rendering_router
from .routers import credits as credits_router
from .routers import analytics as analytics_router
from .routers import dev as dev_router

app = FastAPI(title="ColKarta Prototype API", version="0.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve local storage files for prototype (absolute path so CWD-independent)
STORAGE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "storage"))
os.makedirs(STORAGE_ROOT, exist_ok=True)
app.mount("/files", StaticFiles(directory=STORAGE_ROOT), name="files")


def ensure_user_profile_columns():
    column_defs = {
        "phone": "TEXT",
        "job_title": "TEXT",
        "address_line1": "TEXT",
        "address_line2": "TEXT",
        "city": "TEXT",
        "state": "TEXT",
        "postal_code": "TEXT",
        "country": "TEXT",
        "profile_image_url": "TEXT",
    }
    with engine.begin() as conn:
        inspector = inspect(conn)
        existing = {col["name"] for col in inspector.get_columns("users")}
        for column, ddl in column_defs.items():
            if column not in existing:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {column} {ddl}"))


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    ensure_user_profile_columns()


@app.get("/")
async def root():
    return {"name": "ColKarta Prototype API", "docs": "/docs"}


# Routers
app.include_router(auth_router.router, prefix="/auth", tags=["auth"])
app.include_router(companies_router.router, prefix="/companies", tags=["companies"])
app.include_router(users_router.router, prefix="/users", tags=["users"])
app.include_router(templates_router.router, prefix="/templates", tags=["templates"])
app.include_router(rendering_router.router, prefix="/render", tags=["rendering"])
app.include_router(credits_router.router, prefix="/credits", tags=["credits"])
app.include_router(analytics_router.router, prefix="/analytics", tags=["analytics"])
app.include_router(dev_router.router, prefix="/dev", tags=["dev"])