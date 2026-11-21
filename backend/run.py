import os
import sys
from app import create_app
from app.extensions import db
from config import Config

app = create_app(Config)

# ── DB init runs on every startup (gunicorn imports this module) ──────────────
def setup_database():
    """Initializes database tables and seeds demo data if empty."""
    with app.app_context():
        try:
            db.create_all()
            print(f"[CrimsonFlow] Database Engine: {getattr(Config, 'DB_ENGINE_TYPE', 'Active')}")

            from app.models.user import User
            if User.query.count() == 0:
                print("[CrimsonFlow] Empty database detected. Auto-seeding demo accounts...")
                from app.seed import seed_database
                seed_database()
                print("[CrimsonFlow] Seed complete.")
        except Exception as e:
            print(f"[CrimsonFlow] DB init notice: {e}")

# Always run on import (covers gunicorn + direct python run.py)
setup_database()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"\n========================================================")
    print(f"  CRIMSONFLOW – BLOOD DONOR MANAGEMENT SYSTEM")
    print(f"  Tagline: Every Drop Counts, Every Life Matters.")
    print(f"========================================================")
    print(f"  Running at: http://127.0.0.1:{port}")
    print(f"  API:        http://127.0.0.1:{port}/api")
    print(f"  Health:     http://127.0.0.1:{port}/api/health")
    print(f"========================================================\n")
    app.run(host='0.0.0.0', port=port, debug=True)
