"""
Application Configuration
==========================
All config loaded from environment variables.
No hardcoded credentials — ever.
"""

import os
from dotenv import load_dotenv

load_dotenv()  # Load from .env file if present


class AppConfig:
    # ── Required ───────────────────────────────────────────────────────────────
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "your_gemini_api_key_here")

    # ── Model Config ───────────────────────────────────────────────────────────
    # gemini-1.5-flash  → Fast, cost-effective (recommended)
    # gemini-1.5-pro    → Higher quality, slower, more expensive
    # gemini-1.0-pro    → Legacy, stable
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    # ── App Settings ───────────────────────────────────────────────────────────
    APP_TITLE: str = "CareerCompass AI"
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "1024"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    def validate(self):
        """Validate required configuration on startup."""
        errors = []
        if not self.GEMINI_API_KEY or self.GEMINI_API_KEY == "your_gemini_api_key_here":
            errors.append("GEMINI_API_KEY is not set in environment variables")
        if errors:
            raise EnvironmentError(
                "Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors)
            )
