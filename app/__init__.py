from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_cors import CORS
from config import Config, DevelopmentConfig, TestingConfig, ProductionConfig
import os

# Create single db instance
db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class=None):
    app = Flask(__name__)
    
    # Determine config based on environment
    if config_class is None:
        env = os.environ.get('FLASK_ENV', 'development')
        if env == 'production':
            config_class = ProductionConfig
        elif env == 'testing':
            config_class = TestingConfig
        else:
            config_class = DevelopmentConfig
    
    app.config.from_object(config_class)
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    CORS(app)
    
    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    @login_manager.user_loader
    def load_user(user_id):
        # Import here to avoid circular imports
        from app.models.user import User
        return User.query.get(int(user_id))
    
    # Import models here to register them with SQLAlchemy
    from app.models import user, consultation, test_costs
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.consultation import consultation_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(consultation_bp)
    
    # Create database tables within app context
    with app.app_context():
        try:
            db.create_all()
            print("Database tables created successfully")
            
            # Initialize test costs AFTER tables are created
            from app.services.cost_estimation import CostEstimationService
            try:
                cost_service = CostEstimationService()
                print("Cost estimation service initialized")
            except Exception as e:
                print(f"Warning: Could not initialize cost service: {e}")
        except Exception as e:
            print(f"Database initialization error: {e}")
    
    return app
