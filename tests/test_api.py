import pytest
import json
from app import create_app, db
from app.models.user import User
from config import TestingConfig

@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app(TestingConfig)
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()

def test_health_endpoint(client):
    """Test API health check"""
    response = client.get('/api/auth/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'

def test_app_creation(app):
    """Test that app is created successfully"""
    assert app is not None
    assert app.config['TESTING'] is True

def test_user_registration(client):
    """Test user registration endpoint"""
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpassword123'
    }
    
    response = client.post('/api/auth/register', 
                          data=json.dumps(user_data),
                          content_type='application/json')
    
    # Should create user successfully
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['message'] == 'Registration successful'
    assert data['user']['username'] == 'testuser'
