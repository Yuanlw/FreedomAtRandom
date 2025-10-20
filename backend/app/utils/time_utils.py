from datetime import datetime, time
from typing import Dict, Tuple

class TimeUtils:
    # 用餐时间段定义
    MEAL_PERIODS = {
        "breakfast": (time(6, 0), time(10, 30)),
        "lunch": (time(11, 0), time(14, 0)),
        "afternoon_tea": (time(14, 30), time(17, 0)),
        "dinner": (time(17, 30), time(21, 0)),
        "late_night": (time(21, 0), time(2, 0))
    }
    
    # 不同时间段的权重
    TIME_WEIGHTS = {
        "breakfast": {
            "早餐店": 1.2,
            "面包店": 1.2,
            "咖啡厅": 1.1,
            "其他": 0.8
        },
        "lunch": {
            "快餐": 1.2,
            "商务餐厅": 1.1,
            "其他": 1.0
        },
        "afternoon_tea": {
            "咖啡厅": 1.2,
            "甜品店": 1.2,
            "茶馆": 1.1,
            "其他": 0.9
        },
        "dinner": {
            "火锅": 1.2,
            "烧烤": 1.2,
            "正餐": 1.1,
            "其他": 1.0
        },
        "late_night": {
            "烧烤": 1.3,
            "小吃": 1.2,
            "快餐": 1.1,
            "其他": 0.9
        }
    }
    
    @staticmethod
    def get_current_period() -> str:
        """获取当前时间段"""
        current_time = datetime.now().time()
        
        for period, (start, end) in TimeUtils.MEAL_PERIODS.items():
            # 处理跨午夜的情况
            if period == "late_night":
                if current_time >= start or current_time <= end:
                    return period
            elif start <= current_time <= end:
                return period
        
        return "other"
    
    @staticmethod
    def calculate_time_weights(
        current_time: datetime,
        restaurant_type: str
    ) -> Dict[str, float]:
        """
        计算基于时间的推荐权重
        
        Args:
            current_time: 当前时间
            restaurant_type: 餐厅类型
            
        Returns:
            包含时间权重的字典
        """
        period = TimeUtils.get_current_period()
        
        # 获取当前时间段的权重映射
        period_weights = TimeUtils.TIME_WEIGHTS.get(period, {"其他": 1.0})
        
        # 获取餐厅类型对应的权重，如果没有特定权重则使用"其他"的权重
        time_weight = period_weights.get(restaurant_type, period_weights.get("其他", 1.0))
        
        # 周末权重调整
        is_weekend = current_time.weekday() >= 5
        weekend_weight = 1.1 if is_weekend else 1.0
        
        # 节假日权重（这里可以添加节假日判断逻辑）
        is_holiday = False  # 需要实现节假日判断
        holiday_weight = 1.2 if is_holiday else 1.0
        
        weights = {
            "time_weight": time_weight,
            "weekend_weight": weekend_weight,
            "holiday_weight": holiday_weight
        }
        
        return weights 