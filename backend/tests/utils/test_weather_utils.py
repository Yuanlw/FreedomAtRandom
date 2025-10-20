import pytest
from app.utils.weather_utils import WeatherUtils

class TestWeatherUtils:
    def test_get_weather_weight(self):
        """测试获取天气权重"""
        # 测试已知天气类型
        assert WeatherUtils.get_weather_weight("晴") == 1.0
        assert WeatherUtils.get_weather_weight("小雨") == 0.6
        assert WeatherUtils.get_weather_weight("大雪") == 0.2
        
        # 测试未知天气类型
        assert WeatherUtils.get_weather_weight("未知天气") == 0.5

    def test_calculate_temperature_weight(self):
        """测试计算温度权重"""
        # 测试适宜温度
        assert WeatherUtils.calculate_temperature_weight(20) == 1.0
        
        # 测试低温
        assert WeatherUtils.calculate_temperature_weight(5) == 0.5
        assert WeatherUtils.calculate_temperature_weight(-10) == 0.1  # 最小值
        
        # 测试高温
        assert WeatherUtils.calculate_temperature_weight(30) == 0.75
        assert WeatherUtils.calculate_temperature_weight(40) == 0.1  # 最小值

    def test_calculate_recommendation_weights(self):
        """测试计算推荐权重"""
        # 测试晴天适宜温度
        weights = WeatherUtils.calculate_recommendation_weights("晴", 20)
        assert weights["indoor_weight"] == 1.0
        assert weights["outdoor_weight"] == 1.0
        assert weights["delivery_weight"] == 0.8
        assert weights["hot_food_weight"] == 0.8
        assert weights["cold_food_weight"] == 0.8
        assert weights["soup_weight"] == 1.0
        
        # 测试雨天低温
        weights = WeatherUtils.calculate_recommendation_weights("小雨", 5)
        assert weights["indoor_weight"] == 1.0
        assert weights["outdoor_weight"] < 1.0
        assert weights["delivery_weight"] == 1.0
        assert weights["hot_food_weight"] == 1.2
        assert weights["cold_food_weight"] == 0.8
        assert weights["soup_weight"] == 1.2
        
        # 测试高温天气
        weights = WeatherUtils.calculate_recommendation_weights("晴", 35)
        assert weights["indoor_weight"] == 1.0
        assert weights["outdoor_weight"] < 1.0
        assert weights["delivery_weight"] == 1.0
        assert weights["hot_food_weight"] == 0.8
        assert weights["cold_food_weight"] == 1.2
        assert weights["soup_weight"] == 1.0 