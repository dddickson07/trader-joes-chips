"""Centralized config loaded from environment / .env."""
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(REPO_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = f"sqlite:///{DATA_DIR / 'db.sqlite'}"

    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "tj-ranker (local dev)"

    products_seed_path: Path = DATA_DIR / "products_seed.json"
    weights_path: Path = REPO_ROOT / "backend" / "weights.toml"


settings = Settings()
