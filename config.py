import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-this-secret-key")
    DATABASE = os.getenv("DATABASE_PATH", str(BASE_DIR / "uniquefabricators.db"))
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
    PERMANENT_SESSION_LIFETIME = timedelta(days=1)

    COMPANY_NAME = "Unique Fabricators"
    COMPANY_TAGLINE = "Engineering strength. Building trust."
    COMPANY_EMAIL = os.getenv("COMPANY_EMAIL", "admin@uniquefabricators.com")
    COMPANY_PHONE = os.getenv("COMPANY_PHONE", "+91 00000 00000")
    COMPANY_ADDRESS = os.getenv("COMPANY_ADDRESS", "Add your official company address")
