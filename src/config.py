from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv
from supabase import Client, create_client


load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_env: str
    api_prefix: str
    allowed_origins: tuple[str, ...]
    supabase_url: str
    supabase_key: str
    tickets_table: str
    notes_table: str
    ticket_suffix_rpc: str


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if value is None or not value.strip():
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value.strip()


def _required_csv_env(name: str) -> tuple[str, ...]:
    raw_value = _required_env(name)
    values = tuple(value.strip() for value in raw_value.split(",") if value.strip())
    if not values:
        raise RuntimeError(f"Environment variable must contain at least one value: {name}")
    return values


@lru_cache
def get_settings() -> Settings:
    return Settings(
        app_name=_required_env("APP_NAME"),
        app_env=_required_env("APP_ENV"),
        api_prefix=_required_env("API_PREFIX"),
        allowed_origins=_required_csv_env("ALLOWED_ORIGINS"),
        supabase_url=_required_env("SUPABASE_URL"),
        supabase_key=_required_env("SUPABASE_KEY"),
        tickets_table=_required_env("SUPABASE_TICKETS_TABLE"),
        notes_table=_required_env("SUPABASE_NOTES_TABLE"),
        ticket_suffix_rpc=_required_env("SUPABASE_TICKET_SUFFIX_RPC"),
    )


@lru_cache
def get_supabase_client() -> Client:
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_key)

