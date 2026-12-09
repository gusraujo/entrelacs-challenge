import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    database_url: str
    jwt_secret: str
    token_lifetime_minutes: int
    reporting_month: str


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=os.environ.get(
            "DATABASE_URL", "postgresql+psycopg://wellbeing:wellbeing@localhost:5432/wellbeing"
        ),
        jwt_secret=os.environ.get("JWT_SECRET", "local-development-secret-not-for-production"),
        token_lifetime_minutes=int(os.environ.get("TOKEN_LIFETIME_MINUTES", "480")),
        reporting_month=os.environ.get("REPORTING_MONTH", "2026-11"),
    )
