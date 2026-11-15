
import os
from app import create_app
from app.extensions import db
from config import Config

app = create_app(Config)


def setup_database():
    """Initialize database tables."""
    with app.app_context():
        try:
            db.create_all()
            print("Connected to database and verified table schema.")
        except Exception as e:
            print(f"Database connection error: {e}")


if __name__ == "__main__":
    setup_database()

    port = int(os.environ.get("PORT", 5000))

    print("\n========================================")
    print("CRIMSONFLOW – BLOOD DONOR MANAGEMENT")
    print("Every Drop Counts, Every Life Matters.")
    print("========================================")
    print(f"Backend running on port {port}")
    print(f"CORS enabled for: {app.config.get('CORS_ORIGINS')}")

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
