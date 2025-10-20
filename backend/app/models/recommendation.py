from datetime import datetime, timedelta
from sqlalchemy import func, text, Float, Column, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import Session, relationship
from app.database import Base
from .restaurant import Restaurant

class Recommendation(Base):
    """餐厅和菜品推荐记录"""
    __tablename__ = 'recommendations'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    restaurant_id = Column(Integer, ForeignKey('restaurants.id'))
    dish_id = Column(Integer, ForeignKey('dishes.id'))
    score = Column(Float, nullable=False)  # 推荐分数
    reason = Column(Text)  # 推荐原因
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联关系
    restaurant = relationship('Restaurant', backref='recommendations')
    dish = relationship('Dish', backref='recommendations')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'restaurant_id': self.restaurant_id,
            'dish_id': self.dish_id,
            'score': self.score,
            'reason': self.reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'restaurant': self.restaurant.to_dict() if self.restaurant else None,
            'dish': self.dish.to_dict() if self.dish else None
        }
    
    def __repr__(self):
        return f'<Recommendation {self.id}>'

# 移除了有问题的 DishRecommendation 类，因为引用了不存在的 Dish 模型和错误的 db 实例