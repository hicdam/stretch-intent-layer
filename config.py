import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()


def _b(name: str, default: bool=False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1","true","yes","on"}

@dataclass(frozen=True)
class Settings:
    env: str = os.getenv("APP_ENV", "development")
    secret_key: str = os.getenv("SECRET_KEY", "dev-only-change-me")
    hash_salt: str = os.getenv("HASH_SALT", "dev-only-hash-salt")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///intent_layer_dev.sqlite3")
    redis_url: str = os.getenv("REDIS_URL", "").strip()
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "").strip()
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5.6").strip()
    compiler_version: str = os.getenv("COMPILER_VERSION", "1.0.0")
    daily_session_limit: int = int(os.getenv("DAILY_SESSION_LIMIT", "20"))
    daily_ip_limit: int = int(os.getenv("DAILY_IP_LIMIT", "60"))
    min_seconds_between_requests: int = int(os.getenv("MIN_SECONDS_BETWEEN_REQUESTS", "2"))
    max_input_chars: int = int(os.getenv("MAX_INPUT_CHARS", "12000"))
    allow_local_fallback: bool = _b("ALLOW_LOCAL_FALLBACK", True)
    store_non_consent_metadata: bool = _b("STORE_NON_CONSENT_METADATA", True)
    public_base_url: str = os.getenv("PUBLIC_BASE_URL", "http://127.0.0.1:8765")

settings = Settings()
