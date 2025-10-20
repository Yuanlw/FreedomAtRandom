from datetime import datetime
from app.database import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship, validates
from app.models.associations import history_preferences

class Preference(Base):
    __tablename__ = 'preferences'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(50), nullable=False)
    weight = Column(Integer, nullable=False)
    description = Column(String(200))
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship('User', back_populates='preferences')
    histories = relationship('History', secondary=history_preferences, back_populates='matched_preferences')
    
    @validates('weight')
    def validate_weight(self, key, weight):
        if not 1 <= weight <= 5:
            raise ValueError("Weight must be between 1 and 5")
        return weight
    
    def __repr__(self):
        return f'<Preference {self.name}: {self.weight}>'
        
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'weight': self.weight,
            'description': self.description,
            'enabled': self.enabled,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

class Dislike(Base):
    __tablename__ = 'dislikes'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(50), nullable=False)
    weight = Column(Integer, nullable=False)
    description = Column(String(200))
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship('User', back_populates='dislikes')
    
    @validates('weight')
    def validate_weight(self, key, weight):
        if not 1 <= weight <= 5:
            raise ValueError("Weight must be between 1 and 5")
        return weight
    
    def __repr__(self):
        return f'<Dislike {self.name}: {self.weight}>'
        
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'weight': self.weight,
            'description': self.description,
            'enabled': self.enabled,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        } 