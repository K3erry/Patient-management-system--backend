from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
import cloudinary
import os

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    
    # FIX CORS - Replace the simple CORS(app) with this:
    CORS(app,
         origins=["*"],  # Allow all origins
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Allowed methods
         allow_headers=["*"],  # Allow all headers
         supports_credentials=True,  # Allow cookies/auth
         max_age=3600)  # Cache preflight requests
    
    # Configure Cloudinary
    cloudinary.config(
        cloud_name=app.config.get('CLOUDINARY_CLOUD_NAME'),
        api_key=app.config.get('CLOUDINARY_API_KEY'),
        api_secret=app.config.get('CLOUDINARY_API_SECRET')
    )
    
    # Register routes - IMPORT INSIDE THE FUNCTION TO AVOID CIRCULAR IMPORTS
    from app.routes.auth import bp as auth_bp
    from app.routes.patients import bp as patients_bp
    from app.routes.appointments import bp as appointments_bp
    from app.routes.dashboard import bp as dashboard_bp
    from app.routes.medications import bp as medications_bp
    from app.routes.reports import bp as reports_bp
    from app.routes.admin import bp as admin_bp  # ADD THIS LINE
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(medications_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(admin_bp)  # ADD THIS LINE
    
    # Add a simple health check route
    @app.route('/')
    def health_check():
        return {
            'message': 'Patient Management API is running',
            'status': 'success',
            'version': '1.0.0'
        }
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    return app