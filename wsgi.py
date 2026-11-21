"""
CrimsonFlow – WSGI Entry Point for Render / Production
Gunicorn imports this module: gunicorn wsgi:app
"""
import sys
import os

# Add backend/ to Python path so 'from app import ...' finds backend/app/
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Use SQLite on Render (persistent disk — not ephemeral like Vercel)
os.environ.setdefault('USE_SQLITE', 'true')

# Import the Flask app from backend/run.py
from run import app  # noqa: E402
