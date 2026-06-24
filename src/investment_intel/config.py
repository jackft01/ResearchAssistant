"""Application configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    db_path: Path
    openai_api_key: str
    sec_user_agent: str
    gdelt_api_base_url: str


def get_config() -> AppConfig:
    return AppConfig(
        db_path=Path(os.getenv("INVESTMENT_INTEL_DB_PATH", "data/investment_intel.sqlite3")),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        sec_user_agent=os.getenv("SEC_USER_AGENT", "InvestmentIntel/0.1 contact@example.com"),
        gdelt_api_base_url=os.getenv(
            "GDELT_API_BASE_URL",
            "https://api.gdeltproject.org/api/v2/doc/doc",
        ),
    )
