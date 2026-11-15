import os
import sys
from app import create_app
from app.extensions import db
from config import Config

app = create_app(Config)

def setup_database():
    """Initializes database tables on startup if not already created."""
    with app.app_context():
        try:
            db.create_all()
            print(f" Database Engine: {getattr(Config, 'DB_ENGINE_TYPE', 'Active')}")
            print(" Connected to database and verified table schema.")

            # Auto-seed if database has no users yet
            from app.models.user import User
            if User.query.count() == 0:
                print("ℹ️ Empty database detected. Auto-seeding demo accounts...")
                from app.seed import seed_database
                seed_database()
        except Exception as e:
            print(f"⚠️ Database connection notice: {e}")

if __name__ == '__main__':
    setup_database()
    port = int(os.environ.get('PORT', 5000))
    print(f"\n========================================================")
    print(f"🩸 CRIMSONFLOW – BLOOD DONOR MANAGEMENT SYSTEM")
    print(f"   Tagline: Every Drop Counts, Every Life Matters.")
    print(f"========================================================")
    print(f"🚀 Application running at:  http://127.0.0.1:{port}")
    print(f"   API endpoints at:        http://127.0.0.1:{port}/api")
    print(f"   Health check at:         http://127.0.0.1:{port}/api/health")
    print(f"   Press CTRL+C to stop the server.")
    print(f"========================================================\n")
    app.run(host='127.0.0.1', port=port, debug=True)
