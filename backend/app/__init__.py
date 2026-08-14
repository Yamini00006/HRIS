from flask import Flask, jsonify
from flask_cors import CORS
from .config import Config
from .extensions import db

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    CORS(app, resources={r'/api/*': {'origins': '*'}})
    from .routes.auth import auth_bp
    from .routes.dashboard import dashboard_bp
    from .routes.payroll import payroll_bp
    from .routes.modules import modules_bp
    from .routes.salary import salary_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/api')
    app.register_blueprint(payroll_bp, url_prefix='/api')
    app.register_blueprint(modules_bp, url_prefix='/api')
    app.register_blueprint(salary_bp, url_prefix='/api')
    @app.errorhandler(404)
    def not_found(_): return jsonify({'error':'Resource not found'}), 404
    @app.errorhandler(500)
    def server_error(_):
        db.session.rollback()
        return jsonify({'error':'Internal server error'}), 500
    with app.app_context():
        from .models import models
        db.create_all()
    return app
