import pytest
from datetime import datetime
from app import create_app, db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.history import History
from app.models.preference import Preference, Dislike
from app.api.recommendation import bp as recommendation_bp

@pytest.fixture
def app():
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:pg1234@localhost:5432/freedom_test'
    return app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def _db(app):
    with app.app_context():
        db.create_all()
        yield db
        db.session.remove()
        db.drop_all()

@pytest.fixture
def session(_db):
    connection = _db.engine.connect()
    transaction = connection.begin()
    
    session = _db.create_scoped_session(
        options={"bind": connection, "binds": {}}
    )
    _db.session = session
    
    yield session
    
    transaction.rollback()
    connection.close()
    session.remove()

@pytest.fixture
def test_user(session):
    user = User(
        username='test_user',
        email='test@example.com',
        password_hash='hashed_password'
    )
    session.add(user)
    session.commit()
    return user

@pytest.fixture
def test_restaurants(session):
    restaurants = [
        Restaurant(
            name='Spicy House',
            cuisine_type='chinese',
            price=80,
            latitude=39.9042,
            longitude=116.4074,
            rating=4.5,
            business_hours='09:00-22:00',
            tags=['spicy', 'sichuan'],
            address='Test Address 1'
        ),
        Restaurant(
            name='Sushi Place',
            cuisine_type='japanese',
            price=150,
            latitude=39.9043,
            longitude=116.4075,
            rating=4.8,
            business_hours='11:00-21:00',
            tags=['sushi', 'seafood'],
            address='Test Address 2'
        ),
        Restaurant(
            name='Burger Joint',
            cuisine_type='american',
            price=60,
            latitude=39.9044,
            longitude=116.4076,
            rating=4.2,
            business_hours='10:00-23:00',
            tags=['burger', 'fast-food'],
            address='Test Address 3'
        )
    ]
    for restaurant in restaurants:
        session.add(restaurant)
    session.commit()
    return restaurants

def test_recommendation_basic(app, client, session, test_user, test_restaurants):
    """测试基本推荐功能"""
    # 设置用户位置
    data = {
        'user_id': test_user.id,
        'location': {
            'latitude': 39.9042,
            'longitude': 116.4074
        },
        'budget': 2,  # 50-100元
        'mode': 'wheel'
    }
    
    response = client.post('/api/recommendations', json=data)
    assert response.status_code == 200
    
    recommendations = response.json.get('recommendations', [])
    assert len(recommendations) > 0
    for rec in recommendations:
        assert 'score' in rec
        assert 0 <= rec['score'] <= 1.0
        assert 'name' in rec
        assert 'distance' in rec
        assert 'price_range' in rec
        assert 'rating' in rec

def test_recommendation_with_preferences(app, client, session, test_user, test_restaurants):
    """测试带有用户偏好的推荐"""
    # 添加用户偏好
    pref = Preference(
        user_id=test_user.id,
        name='spicy',
        weight=5,
        enabled=True
    )
    session.add(pref)
    session.commit()
    
    # 设置请求数据
    data = {
        'user_id': test_user.id,
        'location': {
            'latitude': 39.9042,
            'longitude': 116.4074
        },
        'preferences': ['spicy'],
        'budget': 2,
        'mode': 'wheel'
    }
    
    response = client.post('/api/recommendations', json=data)
    assert response.status_code == 200
    
    recommendations = response.json.get('recommendations', [])
    assert len(recommendations) > 0
    
    # 验证带有相关标签的餐厅得分更高
    spicy_scores = []
    non_spicy_scores = []
    for rec in recommendations:
        if 'spicy' in rec.get('features', {}):
            spicy_scores.append(rec['score'])
        else:
            non_spicy_scores.append(rec['score'])
    
    if spicy_scores and non_spicy_scores:
        assert max(spicy_scores) > max(non_spicy_scores)

def test_recommendation_with_dislikes(app, client, session, test_user, test_restaurants):
    """测试带有用户不喜欢项的推荐"""
    # 添加用户不喜欢项
    dislike = Dislike(
        user_id=test_user.id,
        name='seafood',
        weight=5,
        enabled=True
    )
    session.add(dislike)
    session.commit()
    
    # 设置请求数据
    data = {
        'user_id': test_user.id,
        'location': {
            'latitude': 39.9042,
            'longitude': 116.4074
        },
        'dislikes': ['seafood'],
        'budget': 2,
        'mode': 'wheel'
    }
    
    response = client.post('/api/recommendations', json=data)
    assert response.status_code == 200
    
    recommendations = response.json.get('recommendations', [])
    # 验证带有不喜欢标签的餐厅被排除或得分较低
    for rec in recommendations:
        if 'seafood' in rec.get('features', {}):
            assert rec['score'] < 0.5

def test_recommendation_with_history_weight(app, client, session, test_user, test_restaurants):
    """测试考虑历史记录权重的推荐"""
    # 创建多个相似的历史记录
    for _ in range(3):
        history = History(
            user_id=test_user.id,
            restaurant_id=test_restaurants[0].id,
            restaurant_name='Spicy House',
            cuisine_type='chinese',
            price=80,
            distance=0.1,
            rating=4.5,
            score=0.9,
            decision_type='single',
            tags=['spicy', 'sichuan']
        )
        session.add(history)
    session.commit()
    
    # 设置请求数据
    data = {
        'user_id': test_user.id,
        'location': {
            'latitude': 39.9042,
            'longitude': 116.4074
        },
        'budget': 2,
        'mode': 'wheel'
    }
    
    response = client.post('/api/recommendations', json=data)
    assert response.status_code == 200
    
    recommendations = response.json.get('recommendations', [])
    # 验证带有相似标签的餐厅得分更高
    spicy_scores = []
    non_spicy_scores = []
    for rec in recommendations:
        if 'spicy' in rec.get('features', {}):
            spicy_scores.append(rec['score'])
        else:
            non_spicy_scores.append(rec['score'])
    
    if spicy_scores and non_spicy_scores:
        assert max(spicy_scores) > max(non_spicy_scores)

def test_history_creation_after_recommendation(app, client, session, test_user, test_restaurants):
    """测试推荐后的历史记录创建"""
    # 设置请求数据
    data = {
        'user_id': test_user.id,
        'location': {
            'latitude': 39.9042,
            'longitude': 116.4074
        },
        'budget': 2,
        'mode': 'wheel'
    }
    
    response = client.post('/api/recommendations', json=data)
    assert response.status_code == 200
    
    recommendations = response.json.get('recommendations', [])
    assert len(recommendations) > 0
    selected_restaurant = recommendations[0]
    
    # 创建历史记录
    history = History(
        user_id=test_user.id,
        restaurant_id=test_restaurants[0].id,
        restaurant_name=selected_restaurant['name'],
        cuisine_type=selected_restaurant['cuisine_type'],
        price=float(selected_restaurant['price_range'].replace('¥', '')),
        distance=selected_restaurant['distance'],
        rating=selected_restaurant['rating'],
        score=selected_restaurant['score'],
        decision_type='single',
        tags=list(selected_restaurant.get('features', {}).keys())
    )
    session.add(history)
    session.commit()
    
    # 验证历史记录已创建
    saved_history = session.query(History).filter_by(user_id=test_user.id).first()
    assert saved_history is not None
    assert saved_history.restaurant_name == selected_restaurant['name']
    assert saved_history.score == selected_restaurant['score']

def test_group_recommendation(app, client, session, test_user, test_restaurants):
    """测试群组推荐功能"""
    # 创建另一个用户及其偏好
    user2 = User(
        username='test_user2',
        email='test2@example.com',
        password_hash='hashed_password'
    )
    session.add(user2)
    session.commit()

    # 用户1喜欢辣
    pref1 = Preference(
        user_id=test_user.id,
        name='spicy',
        weight=5,
        enabled=True
    )
    session.add(pref1)

    # 用户2喜欢海鲜
    pref2 = Preference(
        user_id=user2.id,
        name='seafood',
        weight=5,
        enabled=True
    )
    session.add(pref2)
    session.commit()

    # 设置群组推荐请求数据
    data = {
        'user_ids': [test_user.id, user2.id],
        'location': {
            'latitude': 39.9042,
            'longitude': 116.4074
        },
        'budget': 2,
        'mode': 'group',
        'group_size': 2
    }

    response = client.post('/api/recommendations', json=data)
    assert response.status_code == 200

    recommendations = response.json.get('recommendations', [])
    assert len(recommendations) > 0

    # 验证推荐结果考虑了两个用户的偏好
    for rec in recommendations:
        features = rec.get('features', {})
        if 'spicy' in features and 'seafood' in features:
            assert rec['score'] > 0.5  # 同时满足两个用户偏好的餐厅应该得分较高