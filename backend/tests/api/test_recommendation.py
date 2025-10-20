import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.restaurant import Restaurant
from app.models.user import User
from app.core.security import create_access_token
from datetime import datetime

client = TestClient(app)

class TestRecommendationAPI:
    def test_get_recommendations(self, db, test_user, test_token, test_restaurant):
        """测试获取推荐"""
        response = client.post(
            "/api/v1/recommendations",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 39.9042,
                "longitude": 116.4074,
                "current_time": datetime.now().isoformat(),
                "weather": "晴",
                "temperature": 20
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert len(data["recommendations"]) > 0
        assert data["recommendations"][0]["name"] == "Test Restaurant"

    def test_get_recommendations_with_preferences(self, db, test_user, test_token, test_restaurant):
        """测试带偏好的推荐"""
        # 更新用户偏好
        test_user.preferences.update({
            "favorite_cuisines": ["川菜"],
            "preferred_price_range": "$$",
            "preferred_hours": [11, 12, 13]
        })
        db.commit()
        
        response = client.post(
            "/api/v1/recommendations",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 39.9042,
                "longitude": 116.4074,
                "current_time": datetime.now().isoformat(),
                "weather": "晴",
                "temperature": 20,
                "use_preferences": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert len(data["recommendations"]) > 0
        assert data["recommendations"][0]["name"] == "Test Restaurant"

    def test_get_recommendations_with_history(self, db, test_user, test_token, test_restaurant):
        """测试考虑历史记录的推荐"""
        # 添加历史记录
        from app.models.history import History
        history = History(
            user_id=test_user.id,
            restaurant_id=test_restaurant.id,
            feedback_type="like",
            created_at=datetime.now()
        )
        db.add(history)
        db.commit()
        
        response = client.post(
            "/api/v1/recommendations",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 39.9042,
                "longitude": 116.4074,
                "current_time": datetime.now().isoformat(),
                "weather": "晴",
                "temperature": 20,
                "use_history": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert len(data["recommendations"]) > 0
        assert data["recommendations"][0]["name"] == "Test Restaurant"

    def test_get_recommendations_with_weather(self, db, test_user, test_token, test_restaurant):
        """测试考虑天气的推荐"""
        response = client.post(
            "/api/v1/recommendations",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 39.9042,
                "longitude": 116.4074,
                "current_time": datetime.now().isoformat(),
                "weather": "雨",
                "temperature": 15
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert len(data["recommendations"]) > 0
        # 验证是否优先推荐适合雨天的餐厅
        assert data["recommendations"][0]["tags"] == ["火锅"]  # 假设火锅适合雨天

    def test_get_recommendations_with_time(self, db, test_user, test_token, test_restaurant):
        """测试考虑时间的推荐"""
        # 设置时间为早餐时间
        breakfast_time = datetime.now().replace(hour=8, minute=0)
        
        response = client.post(
            "/api/v1/recommendations",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "latitude": 39.9042,
                "longitude": 116.4074,
                "current_time": breakfast_time.isoformat(),
                "weather": "晴",
                "temperature": 20
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert len(data["recommendations"]) > 0
        # 验证是否优先推荐适合早餐的餐厅
        assert "早餐" in data["recommendations"][0]["tags"] 