import pytest
from datetime import datetime
from app.models.restaurant import Restaurant
from app.models.preference import Preference
from app.utils.recommendation_utils import (
    calculate_time_factor,
    calculate_price_match,
    calculate_preference_match,
    calculate_distance_score,
    calculate_weather_factor,
    calculate_group_size_score
)

@pytest.fixture
def test_restaurant():
    return Restaurant(
        name="Test Restaurant",
        operating_hours={
            "monday": {"open": "09:00", "close": "22:00"},
            "tuesday": {"open": "09:00", "close": "22:00"},
            "wednesday": {"open": "09:00", "close": "22:00"},
            "thursday": {"open": "09:00", "close": "22:00"},
            "friday": {"open": "09:00", "close": "23:00"},
            "saturday": {"open": "10:00", "close": "23:00"},
            "sunday": {"open": "10:00", "close": "22:00"}
        },
        price_range="$$",
        cuisine_types=["川菜", "火锅"],
        tags=["辣", "火锅"],
        seating_capacity=50,
        latitude=39.9042,
        longitude=116.4074
    )

@pytest.fixture
def test_preferences():
    return [
        Preference(name="川菜", weight=5),
        Preference(name="火锅", weight=4),
        Preference(name="辣", weight=3)
    ]

def test_calculate_time_factor(test_restaurant):
    # 测试营业时间内的评分
    current_time = datetime(2024, 1, 1, 12, 0)  # 周一中午12点
    assert calculate_time_factor(test_restaurant, current_time) == 1.0  # 高峰时段

    # 测试非高峰时段的评分
    current_time = datetime(2024, 1, 1, 15, 0)  # 周一下午3点
    assert calculate_time_factor(test_restaurant, current_time) == 0.8

    # 测试非营业时间的评分
    current_time = datetime(2024, 1, 1, 23, 0)  # 周一晚上11点
    assert calculate_time_factor(test_restaurant, current_time) == 0.2

def test_calculate_price_match(test_restaurant):
    # 测试价格匹配
    assert calculate_price_match(test_restaurant, "$$") == 0.5
    assert calculate_price_match(test_restaurant, "$$$") == 0.5
    assert calculate_price_match(test_restaurant, "$") == 0.2

def test_calculate_preference_match(test_restaurant, test_preferences):
    # 测试偏好匹配
    score = calculate_preference_match(test_restaurant, test_preferences)
    assert score > 0.5  # 应该有较高的匹配度

    # 测试无偏好时的默认值
    assert calculate_preference_match(test_restaurant, []) == 0.5

def test_calculate_distance_score(test_restaurant):
    # 测试相同位置的评分
    assert calculate_distance_score(test_restaurant, 39.9042, 116.4074) == 1.0

    # 测试较远距离的评分
    score = calculate_distance_score(test_restaurant, 39.9142, 116.4174)
    assert 0 < score < 1.0

def test_calculate_weather_factor():
    # 测试晴天
    assert calculate_weather_factor("sunny", 20) > 0.8

    # 测试雨天
    assert calculate_weather_factor("rain", 20) < 0.5

    # 测试极端温度
    assert calculate_weather_factor("sunny", 35) < 0.5

def test_calculate_group_size_score(test_restaurant):
    # 测试理想人数
    assert calculate_group_size_score(test_restaurant, 25) == 1.0  # 50% capacity

    # 测试人数过少
    assert calculate_group_size_score(test_restaurant, 5) < 1.0

    # 测试人数过多
    assert calculate_group_size_score(test_restaurant, 60) < 1.0

    # 测试无容量信息
    test_restaurant.seating_capacity = None
    assert calculate_group_size_score(test_restaurant, 10) == 0.5 