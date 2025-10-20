from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Feedback(Base):
    __tablename__ = 'feedbacks'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    restaurant_id = Column(Integer, ForeignKey('restaurants.id', ondelete='SET NULL'))
    cuisine_type = Column(String(50))
    rating = Column(Float, nullable=False)
    price_rating = Column(Integer)
    service_rating = Column(Integer)
    environment_rating = Column(Integer)
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship('User', backref='feedbacks')
    restaurant = relationship('Restaurant', backref='feedbacks')
    
    def __repr__(self):
        return f'<Feedback {self.id} from User {self.user_id} for Restaurant {self.restaurant_id}>' 