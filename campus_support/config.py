from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    secret_key: str
    database_path: str
    groq_api_key: str | None
    groq_model: str
    testing: bool = False


def load_settings(testing: bool = False) -> Settings:
    load_dotenv(BASE_DIR / ".env")

    default_db = BASE_DIR / "instance" / "campus_support.sqlite3"
    return Settings(
        secret_key=os.getenv("SECRET_KEY", "dev-campus-support-secret"),
        database_path=os.getenv("DATABASE_PATH", str(default_db)),
        groq_api_key=os.getenv("GROQ_API_KEY") or None,
        groq_model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        testing=testing,
    )
