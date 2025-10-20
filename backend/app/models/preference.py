from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

# 用户偏好关联表
user_preferences = Table(
    'user_preferences',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('preference_id', Integer, ForeignKey('preferences.id'), primary_key=True),
    extend_existing=True
)

class Preference(Base):
    __tablename__ = 'preferences'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    name = Column(String, index=True)
    weight = Column(Float, default=1.0)
    created_at = Column(String, default=datetime.utcnow)
    
    # 关系
    users = relationship("User", secondary=user_preferences, back_populates="preferences")

class Dislike(Base):
    __tablename__ = 'dislikes'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    name = Column(String, index=True)
    created_at = Column(String, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="dislikes")
