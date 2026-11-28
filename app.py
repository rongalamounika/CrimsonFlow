"""
CrimsonFlow – Universal Application Entry Point
Supports:
  - gunicorn app:app
  - gunicorn wsgi:app
  - python app.py
"""
import sys
import os

# 1. Resolve backend path and add to sys.path
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# 2. Force SQLite mode on Render (persistent disk)
os.environ.setdefault('USE_SQLITE', 'true')

# 3. If imported as module 'app', remove this module from sys.modules
# so internal imports like 'from app import create_app' can load the package from backend/app
if 'app' in sys.modules:
    del sys.modules['app']

# 4. Import the real app package and the instantiated app from run.py
import app as real_app_package  # noqa: E402
from run import app as flask_app  # noqa: E402

# 5. Attach the Flask app instance to the package so 'gunicorn app:app' finds it
real_app_package.app = flask_app
app = flask_app

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
