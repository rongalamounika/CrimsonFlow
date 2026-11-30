import os
from flask import Flask, jsonify, send_from_directory
from config import Config
from app.extensions import db, bcrypt, cors, migrate, jwt, limiter

def create_app(config_class=Config):
    """Application factory pattern for CrimsonFlow Blood Donor Management System."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)

    # Initialize CORS:
    # NOTE: supports_credentials=True is incompatible with origins="*" (browser blocks it).
    # We use JWT Bearer tokens (Authorization header) — cookies not needed — so
    # supports_credentials can be False, allowing wildcard origin to work correctly.
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": "*"}},
        supports_credentials=False,
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "X-Requested-With"]
    )

    # JWT Error handlers for consistent JSON API responses
    @jwt.unauthorized_loader
    def custom_unauthorized_response(callback):
        return jsonify({
            'success': False,
            'status_code': 401,
            'message': 'Missing or missing Authorization header. Please login.'
        }), 401

    @jwt.invalid_token_loader
    def custom_invalid_token_response(callback):
        return jsonify({
            'success': False,
            'status_code': 401,
            'message': 'The provided authentication token is invalid or corrupted.'
        }), 401

    @jwt.expired_token_loader
    def custom_expired_token_response(jwt_header, jwt_payload):
        return jsonify({
            'success': False,
            'status_code': 401,
            'message': 'Your session has expired. Please log in again.'
        }), 401

    # Register API blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.donor_routes import donor_bp
    from app.routes.request_routes import request_bp
    from app.routes.response_routes import response_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.notification_routes import notification_bp
    from app.routes.dashboard_routes import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(donor_bp)
    app.register_blueprint(request_bp)
    app.register_blueprint(response_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(dashboard_bp)

    # Health check route
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'application': 'CrimsonFlow – Blood Donor Management System',
            'tagline': 'Every Drop Counts, Every Life Matters',
            'version': '1.0.0'
        }), 200

    # Path to frontend directory for direct server serving
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'frontend'))

    # Static frontend files route: allows accessing the full application at http://127.0.0.1:5000 directly
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        # Don't intercept API routes
        if path.startswith('api/') or path == 'api':
            return jsonify({'success': False, 'message': 'API endpoint not found'}), 404

        clean_path = path
        if clean_path.startswith('frontend/'):
            clean_path = clean_path[len('frontend/'):]

        if not clean_path or clean_path == '/':
            return send_from_directory(frontend_dir, 'index.html')

        file_path = os.path.join(frontend_dir, clean_path)
        if os.path.isfile(file_path):
            return send_from_directory(frontend_dir, clean_path)

        # Support clean URLs without .html (e.g., /about -> about.html)
        if os.path.isfile(file_path + '.html'):
            return send_from_directory(frontend_dir, clean_path + '.html')

        if os.path.isdir(file_path):
            index_file = os.path.join(file_path, 'index.html')
            if os.path.isfile(index_file):
                return send_from_directory(file_path, 'index.html')

        return send_from_directory(frontend_dir, 'index.html')

    # Global HTTP error handlers
    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            'success': False,
            'status_code': 405,
            'message': 'Method not allowed for this endpoint.'
        }), 405

    @app.errorhandler(429)
    def ratelimit_handler(e):
        return jsonify({
            'success': False,
            'status_code': 429,
            'message': f"Rate limit exceeded: {e.description}"
        }), 429

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            'success': False,
            'status_code': 500,
            'message': 'Internal server error occurred. Please try again later.'
        }), 500

    return app
