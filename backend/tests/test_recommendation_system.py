import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.restaurant import Restaurant
from app.models.user import User, Preference, Dislike
from app.utils.recommendation_utils import RecommendationUtils
from datetime import datetime, time
import json

client = TestClient(app)

@pytest.fixture
def test_restaurant():
    """创建测试餐厅"""
    return Restaurant(
        name="测试餐厅",
        address="测试地址",
        latitude=39.9042,
        longitude=116.4074,
        cuisine_types=["中餐", "川菜"],
        price_range="中等",
        rating=4.5,
        operating_hours={
            "weekday": {
                "open": "09:00",
                "close": "22:00"
            },
            "weekend": {
                "open": "10:00",
                "close": "23:00"
            }
        },
        seating_capacity=50
    )

@pytest.fixture
def test_user():
    """创建测试用户"""
    return User(
        username="testuser",
        email="test@example.com",
        preferences=[
            Preference(cuisine_type="中餐", weight=1.0),
            Preference(cuisine_type="川菜", weight=0.8)
        ],
        dislikes=[
            Dislike(cuisine_type="日料")
        ]
    )

def test_recommendation_utils():
    """测试推荐工具类"""
    # 测试时间因素计算
    current_time = time(12, 0)  # 中午12点
    operating_hours = {
        "weekday": {
            "open": "09:00",
            "close": "22:00"
        }
    }
    time_factor = RecommendationUtils.calculate_time_factor(current_time, operating_hours)
    assert 0.8 <= time_factor <= 1.0  # 午餐时间应该有较高权重
    
    # 测试价格匹配计算
    price_range = "中等"
    user_budget = 100
    price_match = RecommendationUtils.calculate_price_match(price_range, user_budget)
    assert 0.8 <= price_match <= 1.0
    
    # 测试偏好匹配计算
    preferences = [Preference(cuisine_type="中餐", weight=1.0)]
    cuisine_types = ["中餐", "川菜"]
    preference_match = RecommendationUtils.calculate_preference_match(preferences, cuisine_types)
    assert preference_match > 0
    
    # 测试距离分数计算
    distance = 1.5  # 1.5公里
    distance_score = RecommendationUtils.calculate_distance_score(distance)
    assert 0.8 <= distance_score <= 1.0

def test_recommendation_api(test_restaurant, test_user):
    """测试推荐API"""
    # 测试获取推荐
    response = client.post(
        "/api/v1/restaurants/recommend",
        json={
            "user_id": test_user.id,
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 25,
            "group_size": 2
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "recommendations" in data
    assert len(data["recommendations"]) > 0
    
    # 测试无效用户ID
    response = client.post(
        "/api/v1/restaurants/recommend",
        json={
            "user_id": 999999,
            "latitude": 39.9042,
            "longitude": 116.4074
        }
    )
    assert response.status_code == 404
    
    # 测试无效坐标
    response = client.post(
        "/api/v1/restaurants/recommend",
        json={
            "user_id": test_user.id,
            "latitude": 999,
            "longitude": 999
        }
    )
    assert response.status_code == 400

def test_recommendation_factors(test_restaurant, test_user):
    """测试推荐因素的综合影响"""
    # 测试天气影响
    sunny_recommendations = RecommendationUtils.get_recommendations(
        test_user,
        test_restaurant,
        weather="晴",
        temperature=25
    )
    rainy_recommendations = RecommendationUtils.get_recommendations(
        test_user,
        test_restaurant,
        weather="雨",
        temperature=15
    )
    assert sunny_recommendations != rainy_recommendations
    
    # 测试时间影响
    lunch_time = time(12, 0)
    dinner_time = time(18, 0)
    lunch_recommendations = RecommendationUtils.get_recommendations(
        test_user,
        test_restaurant,
        current_time=lunch_time
    )
    dinner_recommendations = RecommendationUtils.get_recommendations(
        test_user,
        test_restaurant,
        current_time=dinner_time
    )
    assert lunch_recommendations != dinner_recommendations
    
    # 测试用户偏好影响
    user_with_preferences = test_user
    user_without_preferences = User(username="nopref", email="nopref@example.com")
    pref_recommendations = RecommendationUtils.get_recommendations(
        user_with_preferences,
        test_restaurant
    )
    no_pref_recommendations = RecommendationUtils.get_recommendations(
        user_without_preferences,
        test_restaurant
    )
    assert pref_recommendations != no_pref_recommendations

def test_recommendation_limits():
    """测试推荐限制"""
    # 测试距离限制
    response = client.post(
        "/api/v1/restaurants/recommend",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "max_distance": 1.0  # 1公里限制
        }
    )
    assert response.status_code == 200
    data = response.json()
    for restaurant in data["recommendations"]:
        assert restaurant["distance"] <= 1.0
    
    # 测试价格限制
    response = client.post(
        "/api/v1/restaurants/recommend",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "max_price": 50
        }
    )
    assert response.status_code == 200
    data = response.json()
    for restaurant in data["recommendations"]:
        assert restaurant["price_range"] in ["低", "中等"] 