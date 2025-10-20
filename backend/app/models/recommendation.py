from datetime import datetime, timedelta
from sqlalchemy import func, text
from . import db
from .restaurant import Restaurant
from .dish import Dish

class DishRecommendation:
    @staticmethod
    def random_dish(latitude, longitude, user=None, radius_km=5):
        """
        随机推荐一个菜品
        :param latitude: 用户纬度
        :param longitude: 用户经度
        :param user: 用户对象（可选）
        :param radius_km: 搜索半径（公里）
        :return: Dish 对象
        """
        # 计算距离
        distance = func.round(
            func.cast(
                func.earth_distance(
                    func.ll_to_earth(latitude, longitude),
                    func.ll_to_earth(Restaurant.latitude, Restaurant.longitude)
                ) / 1000,  # 转换为公里
                db.Float
            ),
            2  # 保留两位小数
        ).label('distance')
        
        # 基础查询：获取指定范围内的餐厅
        restaurants = db.session.query(
            Restaurant,
            distance
        ).filter(
            distance <= radius_km
        ).subquery()
        
        # 构建菜品查询
        query = Dish.query.join(
            restaurants,
            Dish.restaurant_id == restaurants.c.id
        )
        
        # 如果用户已登录且有偏好设置，应用偏好过滤
        if user and user.preferences:
            prefs = user.preferences
            
            # 应用菜系偏好
            if prefs.cuisine_preferences:
                query = query.join(Restaurant).filter(
                    Restaurant.cuisine.in_(prefs.cuisine_preferences)
                )
            
            # 应用价格范围
            if prefs.price_range:
                price_ranges = [r.split('-') for r in prefs.price_range]
                min_price = min(float(r[0]) for r in price_ranges)
                max_price = max(float(r[1]) for r in price_ranges)
                query = query.filter(Dish.price.between(min_price, max_price))
            
            # 应用辣度偏好
            if prefs.spicy_preference:
                if prefs.spicy_preference == 'not_spicy':
                    query = query.filter(Dish.is_spicy.is_(False))
                elif prefs.spicy_preference == 'spicy':
                    query = query.filter(Dish.is_spicy.is_(True))
        
        # 随机排序并获取一个菜品
        return query.order_by(func.random()).first()

class Recommendation(db.Model):
    """餐厅和菜品推荐记录"""
    __tablename__ = 'recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'))
    dish_id = db.Column(db.Integer, db.ForeignKey('dishes.id'))
    score = db.Column(db.Float, nullable=False)  # 推荐分数
    reason = db.Column(db.Text)  # 推荐原因
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联关系
    restaurant = db.relationship('Restaurant', backref='recommendations')
    dish = db.relationship('Dish', backref='recommendations')
    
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
