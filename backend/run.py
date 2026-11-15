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
            print(" Connected to database and verified table schema.")
        except Exception as e:
            print(f"⚠️ Primary database connection notice: {e}")
            print("💡 Tip: If using MySQL, verify MySQL server is running and credentials in .env are correct.")

if __name__ == '__main__':
    setup_database()
    port = int(os.environ.get('PORT', 5000))
    print(f"\n========================================================")
    print(f"🩸 CRIMSONFLOW – BLOOD DONOR MANAGEMENT SYSTEM")
    print(f"   Tagline: Every Drop Counts, Every Life Matters.")
    print(f"========================================================")
    print(f"🚀 Backend API running on http://127.0.0.1:{port}")
    print(f"   CORS enabled for: {app.config.get('CORS_ORIGINS')}")
    print(f"   Press CTRL+C to stop the server.")
    print(f"========================================================\n")
    app.run(host='127.0.0.1', port=5000, debug=True)
