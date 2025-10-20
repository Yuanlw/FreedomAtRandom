import pytest
import time
from fastapi.testclient import TestClient
from app.main import app
from app.models.restaurant import Restaurant
from app.models.user import User
from app.models.preference import Preference
from sqlalchemy.orm import Session

client = TestClient(app)

@pytest.fixture
def test_data(db_session: Session):
    """创建测试数据"""
    # 创建测试用户
    user = User(
        username="performance_test_user",
        email="performance@example.com",
        hashed_password="hashed_password"
    )
    db_session.add(user)
    db_session.commit()
    
    # 创建测试餐厅
    restaurants = []
    for i in range(100):
        restaurant = Restaurant(
            name=f"Test Restaurant {i}",
            address=f"Test Address {i}",
            latitude=39.9042 + i * 0.001,
            longitude=116.4074 + i * 0.001,
            cuisine_types=["中餐", "火锅"],
            price_range="$$",
            rating=4.5,
            operating_hours={
                "monday": {"open": "09:00", "close": "22:00"},
                "tuesday": {"open": "09:00", "close": "22:00"},
                "wednesday": {"open": "09:00", "close": "22:00"},
                "thursday": {"open": "09:00", "close": "22:00"},
                "friday": {"open": "09:00", "close": "22:00"},
                "saturday": {"open": "10:00", "close": "23:00"},
                "sunday": {"open": "10:00", "close": "23:00"}
            },
            tags=["火锅", "烧烤"]
        )
        db_session.add(restaurant)
        restaurants.append(restaurant)
    
    db_session.commit()
    return user, restaurants

def test_recommendation_performance(test_data):
    """测试推荐系统性能"""
    user, _ = test_data
    
    # 测试推荐API响应时间
    start_time = time.time()
    response = client.post(
        f"/api/v1/recommendations/{user.id}",
        json={
            "latitude": 39.9042,
            "longitude": 116.4074,
            "weather": "晴",
            "temperature": 20,
            "group_size": 2,
            "time": "12:00"
        }
    )
    end_time = time.time()
    
    assert response.status_code == 200
    assert end_time - start_time < 1.0  # API响应应该在1秒内
    
    # 测试批量数据处理性能
    data = response.json()
    assert len(data) > 0
    assert isinstance(data, list)

def test_concurrent_requests(test_data):
    """测试并发请求性能"""
    user, _ = test_data
    import concurrent.futures
    
    def make_request():
        response = client.post(
            f"/api/v1/recommendations/{user.id}",
            json={
                "latitude": 39.9042,
                "longitude": 116.4074,
                "weather": "晴",
                "temperature": 20,
                "group_size": 2,
                "time": "12:00"
            }
        )
        return response.status_code
    
    # 并发10个请求
    start_time = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(make_request) for _ in range(10)]
        results = [f.result() for f in futures]
    end_time = time.time()
    
    assert all(code == 200 for code in results)
    assert end_time - start_time < 5.0  # 10个并发请求应该在5秒内完成

def test_memory_usage(test_data):
    """测试内存使用"""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB
    
    # 执行大量推荐请求
    user, _ = test_data
    for _ in range(100):
        client.post(
            f"/api/v1/recommendations/{user.id}",
            json={
                "latitude": 39.9042,
                "longitude": 116.4074,
                "weather": "晴",
                "temperature": 20,
                "group_size": 2,
                "time": "12:00"
            }
        )
    
    final_memory = process.memory_info().rss / 1024 / 1024  # MB
    memory_increase = final_memory - initial_memory
    
    assert memory_increase < 100  # 内存增长应该小于100MB 