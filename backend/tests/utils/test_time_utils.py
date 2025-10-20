import pytest
from datetime import datetime, time
from app.utils.time_utils import TimeUtils

class TestTimeUtils:
    def test_get_current_period(self):
        """测试获取当前时间段"""
        # 测试早餐时间
        test_time = datetime(2024, 1, 1, 8, 0).time()
        assert TimeUtils.get_current_period() == "breakfast"
        
        # 测试午餐时间
        test_time = datetime(2024, 1, 1, 12, 0).time()
        assert TimeUtils.get_current_period() == "lunch"
        
        # 测试下午茶时间
        test_time = datetime(2024, 1, 1, 15, 0).time()
        assert TimeUtils.get_current_period() == "afternoon_tea"
        
        # 测试晚餐时间
        test_time = datetime(2024, 1, 1, 18, 0).time()
        assert TimeUtils.get_current_period() == "dinner"
        
        # 测试夜宵时间
        test_time = datetime(2024, 1, 1, 22, 0).time()
        assert TimeUtils.get_current_period() == "late_night"
        
        # 测试凌晨时间
        test_time = datetime(2024, 1, 1, 3, 0).time()
        assert TimeUtils.get_current_period() == "other"

    def test_calculate_time_weights(self):
        """测试计算时间权重"""
        # 测试工作日早餐时间
        test_time = datetime(2024, 1, 1, 8, 0)  # 周一
        weights = TimeUtils.calculate_time_weights(test_time, "早餐店")
        assert weights["time_weight"] == 1.2
        assert weights["weekend_weight"] == 1.0
        assert weights["holiday_weight"] == 1.0
        
        # 测试周末晚餐时间
        test_time = datetime(2024, 1, 6, 19, 0)  # 周六
        weights = TimeUtils.calculate_time_weights(test_time, "火锅")
        assert weights["time_weight"] == 1.2
        assert weights["weekend_weight"] == 1.1
        assert weights["holiday_weight"] == 1.0
        
        # 测试未知餐厅类型
        test_time = datetime(2024, 1, 1, 12, 0)
        weights = TimeUtils.calculate_time_weights(test_time, "未知类型")
        assert weights["time_weight"] == 1.0  # 使用默认权重
        assert weights["weekend_weight"] == 1.0
        assert weights["holiday_weight"] == 1.0 