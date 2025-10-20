from typing import Dict, Tuple, List

class WeatherUtils:
    # 天气类型权重映射
    WEATHER_WEIGHTS = {
        # 晴朗天气
        "晴": 1.0,
        "多云": 0.9,
        "少云": 0.95,
        
        # 阴天
        "阴": 0.8,
        
        # 雨天
        "小雨": 0.6,
        "中雨": 0.4,
        "大雨": 0.2,
        "暴雨": 0.1,
        
        # 雪天
        "小雪": 0.5,
        "中雪": 0.3,
        "大雪": 0.2,
        
        # 特殊天气
        "雾": 0.3,
        "霾": 0.2,
        "沙尘": 0.1
    }
    
    @staticmethod
    def calculate_temperature_weight(temperature: float) -> float:
        """
        根据温度计算权重
        适宜温度范围：15-25度，权重为1.0
        温度越远离这个范围，权重越低
        """
        if 15 <= temperature <= 25:
            return 1.0
        elif temperature < 15:
            return max(0.1, 1.0 - (15 - temperature) * 0.05)
        else:  # temperature > 25
            return max(0.1, 1.0 - (temperature - 25) * 0.05)
    
    @staticmethod
    def get_weather_weight(weather_type: str) -> float:
        """获取天气类型对应的权重"""
        return WeatherUtils.WEATHER_WEIGHTS.get(weather_type, 0.5)
    
    @staticmethod
    def calculate_recommendation_weights(
        weather_type: str,
        temperature: float
    ) -> Dict[str, float]:
        """
        计算基于天气的推荐权重
        
        Args:
            weather_type: 天气类型
            temperature: 温度
            
        Returns:
            包含各种场景权重的字典
        """
        weather_weight = WeatherUtils.get_weather_weight(weather_type)
        temp_weight = WeatherUtils.calculate_temperature_weight(temperature)
        
        # 基础权重
        base_weight = (weather_weight + temp_weight) / 2
        
        weights = {
            "indoor_weight": 1.0,  # 室内餐厅基础权重
            "outdoor_weight": base_weight,  # 户外餐厅权重受天气影响
            "delivery_weight": 1.0 if base_weight < 0.5 else 0.8,  # 天气差时外卖权重提高
            "hot_food_weight": 1.2 if temperature < 15 else 0.8,  # 冷天热食权重提高
            "cold_food_weight": 1.2 if temperature > 25 else 0.8,  # 热天冷食权重提高
            "soup_weight": 1.2 if weather_type in ["小雨", "中雨", "大雨"] else 1.0,  # 雨天喝汤
        }
        
        return weights 