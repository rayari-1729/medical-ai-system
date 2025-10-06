from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def validate_registration_data(data):
    """Validate user registration data"""
    errors = []
    
    if not data.get('username') or len(data['username']) < 3:
        errors.append('Username must be at least 3 characters long')
    
    if not data.get('email') or not re.match(r'^[^@]+@[^@]+\.[^@]+$', data['email']):
        errors.append('Invalid email address')
    
    if not data.get('password') or len(data['password']) < 8:
        errors.append('Password must be at least 8 characters long')
    
    return errors

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate input data
        errors = validate_registration_data(data)
        if errors:
            return jsonify({'errors': errors}), 400
        
        # Check if user exists
        existing_user = User.query.filter(
            (User.email == data['email']) | 
            (User.username == data['username'])
        ).first()
        
        if existing_user:
            return jsonify({'error': 'User already exists'}), 409
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        
        return jsonify({
            'message': 'Registration successful',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        from app.models.user import User
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        user = User.query.filter_by(email=data.get('email')).first()
        
        if user and user.check_password(data.get('password')):
            login_user(user)
            return jsonify({
                'message': 'Login successful',
                'user': user.to_dict()
            })
        
        return jsonify({'error': 'Invalid credentials'}), 401
        
    except Exception as e:
        return jsonify({'error': 'Login failed'}), 500

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'})

@auth_bp.route('/profile', methods=['GET'])
@login_required
def profile():
    return jsonify({'user': current_user.to_dict()})

@auth_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'Medical AI API'})
