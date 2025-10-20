import pytest
from datetime import datetime
from app import create_app, db
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.preference import Preference
from app.models.dislike import Dislike
from app.api.recommendation import (
    calculate_preference_match,
    get_recommendations
)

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
def test_user(app):
    with app.app_context():
        user = User(
            username='test_user',
            email='test@example.com',
            password_hash='hashed_password',
            created_at=datetime.utcnow()
        )
        db.session.add(user)
        db.session.commit()
        return user

@pytest.fixture
def test_restaurant(app):
    with app.app_context():
        restaurant = Restaurant(
            name='Test Restaurant',
            cuisine_type='chinese',
            price=100,
            latitude=39.9042,
            longitude=116.4074,
            business_hours='09:00-22:00',
            rating=4.5,
            romantic=True,
            family_friendly=True,
            has_large_tables=True
        )
        db.session.add(restaurant)
        db.session.commit()
        return restaurant

def test_recommendation_with_preferences(app, client, test_user, test_restaurant):
    with app.app_context():
        # 创建用户偏好
        preference = Preference(
            user_id=test_user.id,
            name='chinese',
            weight=5,
            enabled=True
        )
        db.session.add(preference)
        db.session.commit()

        # 测试推荐
        response = client.post('/api/recommendations', json={
            'user_id': test_user.id,
            'location': {'latitude': 39.9042, 'longitude': 116.4074},
            'budget': 2,
            'mode': 'wheel'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'recommendations' in data
        assert len(data['recommendations']) > 0

def test_preference_weight_impact(app, client, test_user, test_restaurant):
    with app.app_context():
        # 创建高权重偏好
        high_pref = Preference(
            user_id=test_user.id,
            name='chinese',
            weight=5,
            enabled=True
        )
        db.session.add(high_pref)
        db.session.commit()

        # 获取推荐
        response = client.post('/api/recommendations', json={
            'user_id': test_user.id,
            'location': {'latitude': 39.9042, 'longitude': 116.4074},
            'budget': 2,
            'mode': 'wheel'
        })
        assert response.status_code == 200
        high_weight_data = response.get_json()

        # 修改为低权重
        high_pref.weight = 1
        db.session.commit()

        # 再次获取推荐
        response = client.post('/api/recommendations', json={
            'user_id': test_user.id,
            'location': {'latitude': 39.9042, 'longitude': 116.4074},
            'budget': 2,
            'mode': 'wheel'
        })
        assert response.status_code == 200
        low_weight_data = response.get_json()

        # 验证权重影响
        assert high_weight_data != low_weight_data

def test_dislike_filtering(app, client, test_user, test_restaurant):
    with app.app_context():
        # 创建不喜欢
        dislike = Dislike(
            user_id=test_user.id,
            name='chinese',
            weight=5,
            enabled=True
        )
        db.session.add(dislike)
        db.session.commit()

        # 测试推荐
        response = client.post('/api/recommendations', json={
            'user_id': test_user.id,
            'location': {'latitude': 39.9042, 'longitude': 116.4074},
            'budget': 2,
            'mode': 'wheel'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'recommendations' in data
        # 验证不喜欢的餐厅类型被过滤
        for rec in data['recommendations']:
            assert rec['cuisine_type'] != 'chinese'

def test_preference_enabled_status(app, client, test_user, test_restaurant):
    with app.app_context():
        # 创建禁用的偏好
        preference = Preference(
            user_id=test_user.id,
            name='chinese',
            weight=5,
            enabled=False
        )
        db.session.add(preference)
        db.session.commit()

        # 测试推荐
        response = client.post('/api/recommendations', json={
            'user_id': test_user.id,
            'location': {'latitude': 39.9042, 'longitude': 116.4074},
            'budget': 2,
            'mode': 'wheel'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'recommendations' in data
        # 验证禁用的偏好不影响推荐
        assert len(data['recommendations']) > 0

def test_preference_weight_impact(app, test_user, test_restaurants):
    """测试偏好权重对推荐结果的影响"""
    with app.app_context():
        # 添加不同权重的偏好
        preferences = [
            Preference(user_id=test_user.id, name='spicy', weight=5),  # 强烈喜欢
            Preference(user_id=test_user.id, name='sweet', weight=2)   # 一般喜欢
        ]
        db.session.add_all(preferences)
        db.session.commit()
        
        # 测试偏好匹配度计算
        spicy_score = calculate_preference_match('spicy', ['spicy', 'sweet'])
        sweet_score = calculate_preference_match('sweet', ['spicy', 'sweet'])
        
        # 验证权重较高的偏好得分更高
        assert spicy_score > sweet_score

def test_dislike_filtering(app, test_user, test_restaurants):
    """测试禁忌过滤功能"""
    with app.app_context():
        # 添加禁忌
        dislike = Dislike(
            user_id=test_user.id,
            name='seafood',
            weight=5,
            enabled=True
        )
        db.session.add(dislike)
        db.session.commit()
        
        # 构造请求数据
        request_data = {
            'user_id': test_user.id,
            'location': {
                'latitude': 39.9042,
                'longitude': 116.4074
            },
            'dislikes': ['seafood']
        }
        
        # 获取推荐结果
        with app.test_client() as client:
            response = client.post('/api/recommendations', json=request_data)
            assert response.status_code == 200
            
            data = response.get_json()
            recommendations = data['recommendations']
            
            # 验证禁忌项被过滤
            assert all(r['cuisine_type'] != 'seafood' for r in recommendations)

def test_preference_enabled_status(app, test_user, test_restaurants):
    """测试偏好启用状态的影响"""
    with app.app_context():
        # 添加一个禁用的偏好
        disabled_pref = Preference(
            user_id=test_user.id,
            name='spicy',
            weight=5,
            enabled=False
        )
        db.session.add(disabled_pref)
        db.session.commit()
        
        # 构造请求数据
        request_data = {
            'user_id': test_user.id,
            'location': {
                'latitude': 39.9042,
                'longitude': 116.4074
            }
        }
        
        # 获取推荐结果
        with app.test_client() as client:
            response = client.post('/api/recommendations', json=request_data)
            assert response.status_code == 200
            
            data = response.get_json()
            recommendations = data['recommendations']
            
            # 验证禁用的偏好不影响推荐结果
            spicy_restaurants = [r for r in recommendations if r['cuisine_type'] == 'spicy']
            non_spicy_restaurants = [r for r in recommendations if r['cuisine_type'] != 'spicy']
            
            # 不应该特别偏好辣的餐厅
            if spicy_restaurants and non_spicy_restaurants:
                spicy_avg_score = sum(r['score'] for r in spicy_restaurants) / len(spicy_restaurants)
                non_spicy_avg_score = sum(r['score'] for r in non_spicy_restaurants) / len(non_spicy_restaurants)
                assert abs(spicy_avg_score - non_spicy_avg_score) < 0.1  # 分数差异不应太大 