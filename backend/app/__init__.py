from flask import Flask, jsonify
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

    # Initialize CORS with allowed origins
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config.get('CORS_ORIGINS', '*')}},
        supports_credentials=True,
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

    # Register blueprints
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

    # Global HTTP error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({
            'success': False,
            'status_code': 404,
            'message': 'Requested API endpoint not found.'
        }), 404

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
