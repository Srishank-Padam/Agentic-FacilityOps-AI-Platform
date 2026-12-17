"""
Enterprise Configuration & Logging Utility for Agentic FacilityOps AI Platform.
Loads optional environment variables cleanly without hardcoding secrets
and configures structured application logging.
"""

import logging
import os
from pathlib import Path
from typing import Dict, Any

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv_if_present() -> None:
    """Lightweight .env loader avoiding mandatory external dependency."""
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                raw = line.strip()
                if not raw or raw.startswith("#") or "=" not in raw:
                    continue
                key, val = raw.split("=", 1)
                key = key.strip()
                val = val.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = val
    except OSError:
        pass


_load_dotenv_if_present()


def get_logger(name: str = "facilityops") -> logging.Logger:
    """Return a configured application logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        level_name = os.environ.get("FACILITYOPS_LOG_LEVEL", "INFO").upper()
        level = getattr(logging, level_name, logging.INFO)
        logger.setLevel(level)

        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


def get_runtime_config() -> Dict[str, Any]:
    """
    Return non-sensitive runtime configuration derived from environment variables
    with safe defaults for offline demonstration.
    """
    llm_api_key = os.environ.get("OPENAI_API_KEY", "") or os.environ.get("GEMINI_API_KEY", "")
    return {
        "environment": os.environ.get("FACILITYOPS_ENV", "production-demo"),
        "db_path": os.environ.get("FACILITYOPS_DB_PATH", str(BASE_DIR / "data" / "facilityops_maintenance.db")),
        "log_level": os.environ.get("FACILITYOPS_LOG_LEVEL", "INFO"),
        "default_currency": os.environ.get("FACILITYOPS_CURRENCY", "INR"),
        "currency_symbol": os.environ.get("FACILITYOPS_CURRENCY_SYMBOL", "₹"),
        "llm_integration_enabled": bool(llm_api_key.strip()),
        "llm_provider": os.environ.get("FACILITYOPS_LLM_PROVIDER", "Offline Deterministic Rule Engine"),
        "campus_name": os.environ.get("FACILITYOPS_CAMPUS_NAME", "Infosys Smart Campus (Simulated Demonstration)")
    }
