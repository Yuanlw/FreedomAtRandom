from sqlalchemy import Column, Integer, String, JSON, DateTime, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class DecisionRoom(Base):
    __tablename__ = 'decision_rooms'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    room_code = Column(String, unique=True, index=True, nullable=False)  # 房间码
    created_by = Column(Integer, ForeignKey('users.id'), nullable=False)  # 创建者
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)  # 过期时间
    is_active = Column(Boolean, default=True)  # 是否活跃
    location = Column(JSON, nullable=False)  # {lat: float, lng: float}
    preferences = Column(JSON, default=dict)  # 共同意向设置
    
    # 关系
    participants = relationship("RoomParticipant", back_populates="room")
    votes = relationship("RoomVote", back_populates="room")
    
    def __repr__(self):
        return f"<DecisionRoom {self.room_code}>"

class RoomParticipant(Base):
    __tablename__ = 'room_participants'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey('decision_rooms.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)  # 可以为空，支持匿名用户
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    name = Column(String, nullable=False)  # 用户名或匿名用户名
    is_creator = Column(Boolean, default=False)  # 是否为创建者
    
    # 关系
    room = relationship("DecisionRoom", back_populates="participants")
    votes = relationship("RoomVote", back_populates="participant")
    
    def __repr__(self):
        return f"<RoomParticipant {self.name} in Room {self.room_id}>"

class RoomVote(Base):
    __tablename__ = 'room_votes'
    __table_args__ = {'extend_existing': True}
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey('decision_rooms.id'), nullable=False)
    participant_id = Column(Integer, ForeignKey('room_participants.id'), nullable=False)
    restaurant_id = Column(Integer, ForeignKey('restaurants.id'), nullable=False)
    vote_type = Column(String, nullable=False)  # 'like', 'dislike', 'skip'
    voted_at = Column(DateTime(timezone=True), server_default=func.now())
    weight = Column(Float, default=1.0)  # 投票权重
    
    # 关系
    room = relationship("DecisionRoom", back_populates="votes")
    participant = relationship("RoomParticipant", back_populates="votes")
    restaurant = relationship("Restaurant")  # 餐厅关系
    
    def __repr__(self):
        return f"<RoomVote {self.vote_type} for Restaurant {self.restaurant_id}>"