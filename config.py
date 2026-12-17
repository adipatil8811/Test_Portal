import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Application configuration."""

    # Use a unique, randomly generated value in production.
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production-1234567890")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    is_vercel = bool(os.getenv("VERCEL"))
    is_prod_env = os.getenv("FLASK_ENV") == "production" or os.getenv("ENV") == "production"

    app_url_env = os.getenv("APP_URL")
    if app_url_env:
        APP_URL = app_url_env.rstrip("/")
    elif is_vercel or is_prod_env:
        APP_URL = "https://testportalgvt.vercel.app"
    elif os.getenv("RENDER_EXTERNAL_URL"):
        APP_URL = os.getenv("RENDER_EXTERNAL_URL").rstrip("/")
    else:
        APP_URL = "http://localhost:5000"

    IS_PRODUCTION = bool(
        is_vercel or is_prod_env or os.getenv("RENDER") or APP_URL.startswith("https://")
    )
    SESSION_COOKIE_SECURE = IS_PRODUCTION
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    db_url = os.getenv("DATABASE_URL")
    if db_url and db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)

    require_persistent_db = os.getenv("REQUIRE_PERSISTENT_DB", "false").lower() in (
        "true", "1", "yes"
    )
    if require_persistent_db and not db_url:
        raise RuntimeError(
            "REQUIRE_PERSISTENT_DB is true, but DATABASE_URL is missing. "
            "Configure a persistent PostgreSQL connection string."
        )

    if os.getenv("VERCEL"):
        INSTANCE_PATH = Path("/tmp")
    else:
        INSTANCE_PATH = BASE_DIR / "instance"
        INSTANCE_PATH.mkdir(exist_ok=True)

    SQLALCHEMY_DATABASE_URI = db_url or f"sqlite:///{INSTANCE_PATH / 'test_portal.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    } if db_url else {}

    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    # No insecure default: set ADMIN_PASSWORD in the deployment environment.
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")

    SEED_DEMO = os.getenv("SEED_DEMO", "false").lower() in ("true", "1", "yes")
    PORTAL_NAME = os.getenv("PORTAL_NAME", "Online Test Portal")
    INSTITUTE_NAME = os.getenv("INSTITUTE_NAME", "GVT")
