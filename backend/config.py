import os
import socket
import urllib.parse
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

def is_mysql_available(host, port, timeout=0.8):
    """Checks if MySQL port is accessible on the target host."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        result = s.connect_ex((host, int(port)))
        s.close()
        return result == 0
    except Exception:
        return False

def _build_db_uri():
    """
    Determine the database URI in priority order:
      1. DATABASE_URL env var  → Neon / PlanetScale / Railway / any external DB
      2. USE_SQLITE=true        → ephemeral SQLite in /tmp  (Vercel fallback)
      3. MySQL env vars         → local MySQL if port 3306 is reachable
      4. SQLite auto-fallback   → local dev without MySQL running
    """

    # ── 1. External DATABASE_URL (Neon, PlanetScale, Railway, Supabase, etc.) ──
    database_url = os.getenv('DATABASE_URL', '').strip()
    if database_url:
        # Neon sends postgres:// — SQLAlchemy needs postgresql://
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        return database_url, 'External DB (DATABASE_URL)'

    # ── 2. Force SQLite (set by api/index.py on Vercel without DATABASE_URL) ──
    use_sqlite = os.getenv('USE_SQLITE', 'false').lower() in ('1', 'true', 'yes')
    # Vercel: only /tmp is writable. Render/local: use basedir (persistent disk)
    is_vercel      = bool(os.getenv('VERCEL') or os.getenv('AWS_LAMBDA_FUNCTION_NAME'))
    is_serverless  = is_vercel and not os.access(basedir, os.W_OK)
    sqlite_base    = '/tmp' if is_serverless else basedir
    sqlite_uri     = f"sqlite:///{os.path.join(sqlite_base, 'blood_donor.sqlite3')}"

    if use_sqlite:
        desc = 'SQLite (/tmp – ephemeral)' if is_serverless else 'SQLite (persistent disk)'
        return sqlite_uri, desc

    # ── 3. Local MySQL if reachable ────────────────────────────────────────────
    db_host     = os.getenv('DB_HOST', 'localhost')
    db_port     = os.getenv('DB_PORT', '3306')
    db_name     = os.getenv('DB_NAME', 'blood_donor_db')
    db_user     = os.getenv('DB_USER', 'root')
    db_password = os.getenv('DB_PASSWORD', '')
    encoded_pw  = urllib.parse.quote_plus(db_password)
    mysql_uri   = f"mysql+pymysql://{db_user}:{encoded_pw}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"

    if is_mysql_available(db_host, db_port):
        return mysql_uri, 'MySQL'

    # ── 4. SQLite auto-fallback ────────────────────────────────────────────────
    return sqlite_uri, 'SQLite (Auto-Fallback: MySQL port 3306 not active)'


_db_uri, _db_engine_type = _build_db_uri()


class Config:
    """Base application configuration loaded from environment variables."""
    SECRET_KEY     = os.getenv('SECRET_KEY',     'default-dev-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default-jwt-dev-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)
    JWT_TOKEN_LOCATION = ['headers', 'cookies']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'

    # Database – resolved at module import time (after env vars are set)
    SQLALCHEMY_DATABASE_URI = _db_uri
    DB_ENGINE_TYPE           = _db_engine_type

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 280,
        'pool_pre_ping': True,
        # For serverless: use a small pool to avoid exhausting connections
        'pool_size': 1,
        'max_overflow': 2,
    }

    # CORS – allow all origins in production (Vercel) and known local origins
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            'CORS_ORIGINS',
            'http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:3000,http://localhost:3000'
        ).split(',')
        if origin.strip()
    ]
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://127.0.0.1:5500')
    BACKEND_URL  = os.getenv('BACKEND_URL',  'http://127.0.0.1:5000')

    # Admin seed defaults
    ADMIN_NAME     = os.getenv('ADMIN_NAME',     'CrimsonFlow Admin')
    ADMIN_EMAIL    = os.getenv('ADMIN_EMAIL',    'admin@example.com')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'system123')

    # Rate Limiting
    RATELIMIT_DEFAULT     = "300 per day; 100 per hour"
    RATELIMIT_STORAGE_URI = "memory://"
