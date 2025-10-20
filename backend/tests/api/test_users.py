import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.models.preference import Preference
from app.core.security import create_access_token
from datetime import datetime

client = TestClient(app)

@pytest.fixture
def test_user(db):
    """创建测试用户"""
    user = User(
        username="test_user",
        email="test@example.com",
        hashed_password="hashed_password",
        preferences={
            'favorite_cuisines': ['川菜', '粤菜'],
            'preferred_price_range': '$$',
            'preferred_hours': [11, 12, 13, 17, 18, 19, 20],
            'dietary_restrictions': [],
            'spicy_preference': 'medium',
            'atmosphere_preference': ['casual'],
            'distance_preference': 3000
        }
    )
    db.add(user)
    db.commit()
    return user

@pytest.fixture
def test_token(test_user):
    """创建测试用户的访问令牌"""
    return create_access_token({"sub": test_user.username})

class TestUserAPI:
    def test_get_user_preferences(self, db, test_user, test_token):
        """测试获取用户偏好设置"""
        # 创建测试偏好
        preference = Preference(
            user_id=test_user.id,
            name="test_preference",
            value="test_value",
            enabled=True
        )
        db.add(preference)
        db.commit()
        
        response = client.get(
            "/api/v1/users/preferences",
            headers={"Authorization": f"Bearer {test_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "preferences" in data
        assert "settings" in data
        assert len(data["preferences"]) == 1
        assert data["preferences"][0]["name"] == "test_preference"
        assert data["settings"]["favorite_cuisines"] == ['川菜', '粤菜']

    def test_initialize_user_preferences(self, db, test_user, test_token):
        """测试初始化用户偏好设置"""
        # 清除现有偏好
        test_user.preferences = {}
        db.commit()
        
        response = client.post(
            "/api/v1/users/preferences/initialize",
            headers={"Authorization": f"Bearer {test_token}"}
        )
        
        assert response.status_code == 200
        assert response.json()["message"] == "Preferences initialized successfully"
        
        # 验证偏好是否被正确初始化
        db.refresh(test_user)
        assert test_user.preferences["favorite_cuisines"] == []
        assert test_user.preferences["preferred_price_range"] == "$$"
        assert test_user.preferences["distance_preference"] == 3000

    def test_update_user_preferences(self, db, test_user, test_token):
        """测试更新用户偏好设置"""
        update_data = {
            "favorite_cuisines": ["川菜", "粤菜", "湘菜"],
            "preferred_price_range": "$$$",
            "distance_preference": 5000
        }
        
        response = client.put(
            "/api/v1/users/preferences",
            headers={"Authorization": f"Bearer {test_token}"},
            json=update_data
        )
        
        assert response.status_code == 200
        assert response.json()["message"] == "Preferences updated successfully"
        
        # 验证偏好是否被正确更新
        db.refresh(test_user)
        assert test_user.preferences["favorite_cuisines"] == ["川菜", "粤菜", "湘菜"]
        assert test_user.preferences["preferred_price_range"] == "$$$"
        assert test_user.preferences["distance_preference"] == 5000

    def test_record_preference_feedback(self, db, test_user, test_token):
        """测试记录用户反馈"""
        # 创建测试餐厅
        from app.models.restaurant import Restaurant
        restaurant = Restaurant(
            name="Test Restaurant",
            address="Test Address",
            latitude=39.9042,
            longitude=116.4074
        )
        db.add(restaurant)
        db.commit()
        
        response = client.post(
            "/api/v1/users/preferences/feedback",
            headers={"Authorization": f"Bearer {test_token}"},
            params={
                "restaurant_id": restaurant.id,
                "feedback_type": "like"
            }
        )
        
        assert response.status_code == 200
        assert response.json()["message"] == "Feedback recorded successfully"
        
        # 验证反馈是否被正确记录
        from app.models.history import History
        history = db.query(History).filter(
            History.user_id == test_user.id,
            History.restaurant_id == restaurant.id
        ).first()
        
        assert history is not None
        assert history.feedback_type == "like"
        assert restaurant.favorite_count == 1 