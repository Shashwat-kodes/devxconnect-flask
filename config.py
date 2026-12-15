import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Render, Neon and some other hosts hand out DATABASE_URL with the old
# "postgres://" scheme, which SQLAlchemy 2.x no longer accepts, and without
# an explicit driver, which newer SQLAlchemy may try to resolve to psycopg
# (v3) instead of the psycopg2-binary we actually install. Normalize both.
_db_url = os.environ.get(
    "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'devxconnect.db')}"
)
if _db_url.startswith("postgres://"):
    _db_url = _db_url.replace("postgres://", "postgresql://", 1)
if _db_url.startswith("postgresql://"):
    _db_url = _db_url.replace("postgresql://", "postgresql+psycopg2://", 1)


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = _db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_TIME_LIMIT = None
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB, mainly to cap avatar uploads
