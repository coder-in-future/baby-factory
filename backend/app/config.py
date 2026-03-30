from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Backend package root (…/backend) — stable DB path regardless of cwd
_BACKEND_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_SQLITE_PATH = (_BACKEND_ROOT / "data" / "baby_factory.db").resolve()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Default: SQLite under backend/data/. Override with DATABASE_URL for PostgreSQL (see docs/FUTURE_SCALING.md).
    database_url: str = f"sqlite:///{_DEFAULT_SQLITE_PATH.as_posix()}"
    api_title: str = "Baby Factory API"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]


settings = Settings()


def ensure_data_dir() -> None:
    if settings.database_url.startswith("sqlite:///"):
        path_part = settings.database_url[len("sqlite:///") :]
        Path(path_part).parent.mkdir(parents=True, exist_ok=True)
