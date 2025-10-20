from datetime import datetime
from app.database import Base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.models.associations import history_preferences

class History(Base):
    __tablename__ = 'histories'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    restaurant_id = Column(Integer, ForeignKey('restaurants.id', ondelete='SET NULL'))
    cuisine_type = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship('User', back_populates='histories')
    restaurant = relationship('Restaurant', back_populates='histories')
    matched_preferences = relationship('Preference', secondary=history_preferences, back_populates='histories')
    
    def __repr__(self):
        return f'<History {self.id}: {self.user_id} - {self.restaurant_id}>'
        
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'restaurant_id': self.restaurant_id,
            'cuisine_type': self.cuisine_type,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        } 