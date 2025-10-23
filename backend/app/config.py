from pydantic import BaseModel
import os
from datetime import timedelta


class Settings(BaseModel):
    app_name: str = "ColKarta Prototype API"
    secret_key: str = os.getenv("SECRET_KEY", "super-secret-key-change-me")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_minutes: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_MINUTES", "60*24*14"))
    sqlite_path: str = os.getenv("SQLITE_PATH", os.path.join(os.path.dirname(__file__), "..", "app.db"))
    storage_root: str = os.getenv("STORAGE_ROOT", os.path.join(os.path.dirname(__file__), "..", "..", "storage"))
    deduct_from_user_first: bool = os.getenv("DEDUCT_FROM_USER_FIRST", "true").lower() == "true"

    @property
    def access_token_expires(self) -> timedelta:
        return timedelta(minutes=self.access_token_expire_minutes)

    @property
    def refresh_token_expires(self) -> timedelta:
        # default 14 days
        return timedelta(days=14)


settings = Settings()