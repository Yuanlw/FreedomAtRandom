import pytest
from flask.testing import FlaskClient
from app import create_app, db
from app.models.restaurant import Restaurant
from app.models.user import User
from app.models.history import History
from app.models.feedback import Feedback
from app.models.preference import Preference, Dislike
from app.api.recommendation import calculate_time_factor, calculate_price_match, calculate_preference_match, calculate_distance_score, calculate_weather_factor, calculate_group_size_score

def test_calculate_time_factor():
    assert calculate_time_factor(12) == 1.2  # 午餐时间
    assert calculate_time_factor(18) == 1.1  # 晚餐时间
    assert calculate_time_factor(9) == 1.0   # 其他时间

def test_calculate_price_match():
    assert calculate_price_match(80, 2) == 1.0   # 在预算范围内
    assert calculate_price_match(30, 2) == 0.8   # 低于预算
    assert calculate_price_match(150, 2) == 0.6  # 高于预算

def test_calculate_preference_match():
    assert calculate_preference_match('chinese', ['chinese']) == 1.2
    assert calculate_preference_match('japanese', ['chinese']) == 1.0

def test_calculate_distance_score():
    assert calculate_distance_score(0.5) == 1.2  # 很近
    assert calculate_distance_score(2) == 1.0    # 中等距离
    assert calculate_distance_score(4) == 0.8    # 较远
    assert calculate_distance_score(6) == 0.6    # 很远

def test_calculate_weather_factor():
    # 测试不同天气条件下的权重因子
    assert calculate_weather_factor('rain', 25) == pytest.approx(0.8, rel=1e-9)
    assert calculate_weather_factor('sunny', 30) == pytest.approx(1.1, rel=1e-9)
    assert calculate_weather_factor('snow', -5) == pytest.approx(0.56, rel=1e-9)
    assert calculate_weather_factor('cloudy', 20) == pytest.approx(1.1, rel=1e-9)

def test_calculate_group_size_score():
    """Test the group size score calculation"""
    # Create a mock restaurant with seating capacity
    class MockRestaurant:
        def __init__(self, seating_capacity):
            self.seating_capacity = seating_capacity
    
    # Test with a restaurant that has 50 seats
    restaurant = MockRestaurant(50)
    
    # Test ideal range (20-80% capacity)
    assert calculate_group_size_score(restaurant, 10) == 1.0  # 20% capacity
    assert calculate_group_size_score(restaurant, 40) == 1.0  # 80% capacity
    assert calculate_group_size_score(restaurant, 25) == 1.0  # Middle of range
    
    # Test below ideal range
    assert calculate_group_size_score(restaurant, 5) == pytest.approx(0.5, rel=1e-9)
    
    # Test above ideal range
    assert calculate_group_size_score(restaurant, 45) == pytest.approx(0.5, rel=1e-9)
    
    # Test edge cases
    assert calculate_group_size_score(restaurant, 0) == 0.0  # Invalid group size
    assert calculate_group_size_score(restaurant, -1) == 0.0  # Invalid group size
    
    # Test with unknown capacity
    restaurant_unknown = MockRestaurant(None)
    assert calculate_group_size_score(restaurant_unknown, 10) == 0.5

def test_recommendation_endpoint(app, client, session, test_user, test_restaurant):
    with app.app_context():
        response = client.post('/api/recommendations', json={
            'user_id': test_user.id,
            'location': {'latitude': 39.9042, 'longitude': 116.4074},
            'budget': 2,
            'mode': 'wheel'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'recommendations' in data

def test_recommendation_edge_cases(app, client, session, test_user):
    with app.app_context():
        # 测试无效用户ID
        response = client.post('/api/recommendations', json={
            'user_id': 999999,
            'location': {'latitude': 39.9042, 'longitude': 116.4074}
        })
        assert response.status_code == 404
        
        # 测试无效位置
        response = client.post('/api/recommendations', json={
            'user_id': test_user.id,
            'location': {'latitude': 'invalid', 'longitude': 'invalid'}
        })
        assert response.status_code == 400 

@pytest.fixture
def test_restaurant(session):
    """创建测试餐厅"""
    restaurant = Restaurant(
        name='Test Restaurant',
        cuisine_type='chinese',
        price=100,
        latitude=39.9042,
        longitude=116.4074,
        business_hours='09:00-22:00',
        rating=4.5,
        seating_capacity=50,
        romantic=True,
        family_friendly=True,
        has_large_tables=True
    )
    session.add(restaurant)
    session.commit()
    return restaurant 