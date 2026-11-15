"""
CrimsonFlow – Vercel Serverless Entry Point
All /api/* requests are routed here by vercel.json.
Flask also serves the frontend at all other paths.
"""

import sys
import os

# ── Step 1: Force SQLite (Vercel file system is read-only except /tmp) ─────────
os.environ['USE_SQLITE'] = 'true'

# ── Step 2: Resolve paths ──────────────────────────────────────────────────────
root_dir    = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
backend_dir = os.path.join(root_dir, 'backend')

if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# ── Step 3: Build Flask app ────────────────────────────────────────────────────
from app import create_app  # noqa: E402

app = create_app()

# ── Step 4: First-run DB init & seed ──────────────────────────────────────────
from app.extensions import db  # noqa: E402

with app.app_context():
    try:
        db.create_all()
        from app.models.user import User  # noqa: E402
        if User.query.count() == 0:
            from app.seed import seed_database  # noqa: E402
            seed_database()
    except Exception as exc:
        print(f"[CrimsonFlow] DB init warning: {exc}")

# Vercel picks up the variable named 'app' automatically as the WSGI handler.
