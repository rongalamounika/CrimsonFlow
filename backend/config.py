import os
import urllib.parse
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    """Base application configuration loaded from environment variables."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-dev-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default-jwt-dev-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)
    JWT_TOKEN_LOCATION = ['headers', 'cookies']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'

    # Database configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '3306')
    DB_NAME = os.getenv('DB_NAME', 'blood_donor_db')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')

    # Encode password to handle special characters safely
    _encoded_password = urllib.parse.quote_plus(DB_PASSWORD)

    # Primary MySQL Connection String
    _mysql_uri = f"mysql+pymysql://{DB_USER}:{_encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"

    # SQLite fallback path for environments without running MySQL daemon
    _sqlite_uri = f"sqlite:///{os.path.join(basedir, 'blood_donor.sqlite3')}"

    # Determine database URI: check explicit env override or fallback
    USE_SQLITE = os.getenv('USE_SQLITE', 'false').lower() in ('1', 'true', 'yes')
    if USE_SQLITE:
        SQLALCHEMY_DATABASE_URI = _sqlite_uri
    else:
        SQLALCHEMY_DATABASE_URI = _mysql_uri

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 280,
        'pool_pre_ping': True,
    }

    # CORS configuration
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            'CORS_ORIGINS',
            'http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:3000,http://localhost:3000'
        ).split(',')
        if origin.strip()
    ]
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://127.0.0.1:5500')

    # Admin seed defaults
    ADMIN_NAME = os.getenv('ADMIN_NAME', 'CrimsonFlow Admin')
    ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', 'admin@example.com')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'system123')

    # Rate Limiting
    RATELIMIT_DEFAULT = "200 per day; 60 per minute"
    RATELIMIT_STORAGE_URI = "memory://"
