import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT_DIR / "data")).resolve()
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{(DATA_DIR / 'assistant.db').as_posix()}",
)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")
SECRET_KEY = os.getenv("SECRET_KEY", "")
ENVIRONMENT = os.getenv(
    "ENVIRONMENT",
    "production" if os.getenv("VERCEL") == "1" else "development",
).lower()
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(4 * 1024 * 1024)))
MAX_PDF_PAGES = int(os.getenv("MAX_PDF_PAGES", "200"))
MAX_DOCUMENT_CHARS = int(os.getenv("MAX_DOCUMENT_CHARS", "2000000"))
MAX_DOCS_PER_USER = int(os.getenv("MAX_DOCS_PER_USER", "20"))
TOKEN_TTL_SECONDS = int(os.getenv("TOKEN_TTL_SECONDS", str(60 * 60 * 12)))
COOKIE_SECURE = ENVIRONMENT == "production"


def validate_config():
    if LLM_PROVIDER not in {"openai", "gemini", "groq"}:
        raise RuntimeError("LLM_PROVIDER must be 'openai', 'gemini', or 'groq'.")
    if ENVIRONMENT == "production" and len(SECRET_KEY) < 32:
        raise RuntimeError("Set a SECRET_KEY of at least 32 characters in production.")
    if ENVIRONMENT == "production" and DATABASE_URL.startswith("sqlite"):
        raise RuntimeError("Production deployments require an external PostgreSQL DATABASE_URL.")


def prepare_storage():
    if not DATABASE_URL.startswith("sqlite"):
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
