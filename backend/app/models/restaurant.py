from sqlalchemy import Column, Integer, String, Float, Boolean, JSON, ARRAY, Index, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Restaurant(Base):
    __tablename__ = "restaurants"
    __table_args__ = (
        Index('idx_location', 'latitude', 'longitude'),
        Index('idx_rating', 'rating'),
        Index('idx_price', 'price_range'),
        Index('idx_cuisine_types', 'cuisine_types', postgresql_using='gin'),
        Index('idx_tags', 'tags', postgresql_using='gin'),
        {'extend_existing': True}
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    address = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    cuisine_types = Column(ARRAY(String), nullable=False)  # List of cuisine types
    price_range = Column(String, nullable=False)  # e.g., "$", "$$", "$$$"
    rating = Column(Float)
    review_count = Column(Integer, default=0)
    image_url = Column(String)
    phone = Column(String)
    website = Column(String)
    operating_hours = Column(JSON, nullable=False)  # {day: {open: "HH:MM", close: "HH:MM"}}
    seating_capacity = Column(Integer, nullable=False)  # 座位容量
    has_indoor_seating = Column(Boolean, default=True)
    has_outdoor_seating = Column(Boolean, default=False)
    
    # 推荐引擎相关字段
    popularity_score = Column(Float, default=0.0)
    average_stay_time = Column(Integer)  # 平均停留时间（分钟）
    peak_hours = Column(JSON)  # 高峰时段 {day: ["HH:MM-HH:MM"]}
    seasonal_score = Column(JSON)  # 季节性评分 {season: float}
    weather_preference = Column(JSON)  # 天气偏好 {weather_type: float}
    tags = Column(JSON, default=list)  # 标签列表
    facilities = Column(JSON, default=dict)  # 设施信息
    special_offers = Column(JSON, default=list)  # 特别优惠
    last_order_time = Column(String)  # 最后点餐时间
    minimum_order_amount = Column(Float, default=0.0)  # 最低消费
    
    # 统计数据
    total_visits = Column(Integer, default=0)  # 总访问量
    monthly_visits = Column(Integer, default=0)  # 月访问量
    favorite_count = Column(Integer, default=0)  # 收藏数
    recommendation_count = Column(Integer, default=0)  # 推荐次数
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Restaurant {self.name}>"
        
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'location': {'latitude': self.latitude, 'longitude': self.longitude},
            'cuisine_types': self.cuisine_types,
            'price_range': self.price_range,
            'rating': self.rating,
            'review_count': self.review_count,
            'image_url': self.image_url,
            'phone': self.phone,
            'website': self.website,
            'operating_hours': self.operating_hours,
            'seating_capacity': self.seating_capacity,
            'popularity_score': self.popularity_score,
            'tags': self.tags,
            'facilities': self.facilities,
            'special_offers': self.special_offers
        }

    @classmethod
    async def get_all(cls):
        """获取所有餐厅"""
        # 这里应该实现数据库查询逻辑
        # 由于我们还没有完整的数据库设置，暂时返回空列表
        return []