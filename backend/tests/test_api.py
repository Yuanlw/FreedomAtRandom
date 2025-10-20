import pytest
import json
from app import create_app, db
from app.models.user import User
from app.models.history import History
from app.models.preference import Preference, Dislike
from datetime import datetime

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:pg1234@localhost:5432/freedom_test'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers():
    # 这里应该实现实际的 JWT token 生成逻辑
    return {
        'Authorization': 'Bearer test_token'
    }

def test_register_user(client):
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'password': 'testpass',
        'email': 'test@example.com'
    })
    assert response.status_code == 201
    data = json.loads(response.data)
    assert 'id' in data
    assert 'token' in data

def test_login_user(client):
    # 先创建用户
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'password': 'testpass',
        'email': 'test@example.com'
    })
    
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'testpass'
    })
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'token' in data

def test_create_preference(client, auth_headers):
    response = client.post('/api/preferences', 
        json={
            'name': 'spicy',
            'weight': 5,
            'description': '喜欢辣的食物',
            'enabled': True
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['name'] == 'spicy'

def test_create_dislike(client, auth_headers):
    response = client.post('/api/dislikes', 
        json={
            'name': 'seafood',
            'weight': 10,
            'description': '对海鲜过敏',
            'enabled': True
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['name'] == 'seafood'

def test_create_history(client, auth_headers):
    response = client.post('/api/histories', 
        json={
            'restaurant_name': 'Test Restaurant',
            'restaurant_image': 'http://example.com/image.jpg',
            'price': 100.0,
            'distance': 1.5,
            'rating': 4.5,
            'tags': ['chinese', 'spicy'],
            'decision_type': 'single',
            'score': 0.8,
            'participants': 1,
            'latitude': 39.9042,
            'longitude': 116.4074,
            'address': 'Test Address'
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['restaurant_name'] == 'Test Restaurant'

def test_get_user_history(client, auth_headers):
    # 先创建历史记录
    client.post('/api/histories', 
        json={
            'restaurant_name': 'Test Restaurant',
            'decision_type': 'single'
        },
        headers=auth_headers
    )
    
    response = client.get('/api/histories', headers=auth_headers)
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) > 0
    assert data[0]['restaurant_name'] == 'Test Restaurant'

def test_update_preference(client, auth_headers):
    # 先创建偏好
    response = client.post('/api/preferences', 
        json={
            'name': 'spicy',
            'weight': 5,
            'enabled': True
        },
        headers=auth_headers
    )
    preference_id = json.loads(response.data)['id']
    
    # 更新偏好
    response = client.put(f'/api/preferences/{preference_id}', 
        json={
            'weight': 8,
            'enabled': False
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['weight'] == 8
    assert data['enabled'] == False 