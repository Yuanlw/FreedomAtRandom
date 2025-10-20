from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, timedelta
import secrets

from app.models.decision_room import DecisionRoom, RoomParticipant, RoomVote
from app.models.restaurant import Restaurant
from app.models.user import User
from app.schemas.decision_room import (
    DecisionRoomCreate, 
    DecisionRoomResponse,
    RoomParticipantCreate,
    RoomParticipantResponse,
    RoomVoteCreate,
    RoomVoteResponse,
    RoomRecommendationRequest,
    RoomRecommendationResponse,
    JoinRoomRequest
)
from app.database import get_db
from app.core.security import get_current_user

router = APIRouter()

def generate_unique_room_code(db: Session) -> str:
    """生成唯一的房间码"""
    while True:
        # 生成6位随机房间码
        room_code = secrets.token_urlsafe(6)[:6].upper()
        existing_room = db.query(DecisionRoom).filter(
            DecisionRoom.room_code == room_code,
            DecisionRoom.is_active == True
        ).first()
        if not existing_room:
            return room_code

@router.post("/rooms", response_model=DecisionRoomResponse)
async def create_decision_room(
    room_data: DecisionRoomCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建多人决策房间"""
    try:
        # 生成唯一的房间码
        room_code = generate_unique_room_code(db)
        
        # 设置24小时后过期
        expires_at = datetime.now() + timedelta(hours=24)
        
        # 创建房间
        decision_room = DecisionRoom(
            room_code=room_code,
            created_by=room_data.created_by,
            expires_at=expires_at,
            location=room_data.location,
            preferences=room_data.preferences or {}
        )
        
        db.add(decision_room)
        db.flush()  # 获取房间ID但不提交事务
        
        # 添加创建者作为第一个参与者
        participant = RoomParticipant(
            room_id=decision_room.id,
            user_id=room_data.created_by,
            name=current_user.username or f"User{room_data.created_by}",
            is_creator=True
        )
        
        db.add(participant)
        db.commit()
        db.refresh(decision_room)
        
        return decision_room
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create decision room: {str(e)}")

@router.post("/rooms/join", response_model=RoomParticipantResponse)
async def join_decision_room(
    join_data: JoinRoomRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """加入多人决策房间"""
    try:
        # 查找房间
        room = db.query(DecisionRoom).filter(
            DecisionRoom.room_code == join_data.room_code,
            DecisionRoom.is_active == True
        ).first()
        
        if not room:
            raise HTTPException(status_code=404, detail="Room not found or expired")
        
        # 检查是否已经过期
        if room.expires_at < datetime.now():
            room.is_active = False
            db.commit()
            raise HTTPException(status_code=400, detail="Room has expired")
        
        # 检查是否已经加入
        existing_participant = db.query(RoomParticipant).filter(
            RoomParticipant.room_id == room.id,
            and_(
                RoomParticipant.user_id == (join_data.user_id or -1),
                RoomParticipant.name == join_data.name
            )
        ).first()
        
        if existing_participant:
            return existing_participant
        
        # 添加参与者
        participant = RoomParticipant(
            room_id=room.id,
            user_id=join_data.user_id,
            name=join_data.name
        )
        
        db.add(participant)
        db.commit()
        db.refresh(participant)
        
        return participant
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to join room: {str(e)}")

@router.get("/rooms/{room_id}/participants", response_model=List[RoomParticipantResponse])
async def get_room_participants(
    room_id: int,
    db: Session = Depends(get_db)
):
    """获取房间中的所有参与者"""
    participants = db.query(RoomParticipant).filter(
        RoomParticipant.room_id == room_id
    ).all()
    
    return participants

@router.post("/rooms/{room_id}/vote", response_model=RoomVoteResponse)
async def submit_vote(
    room_id: int,
    vote_data: RoomVoteCreate,
    db: Session = Depends(get_db)
):
    """提交投票"""
    try:
        # 验证房间存在且活跃
        room = db.query(DecisionRoom).filter(
            DecisionRoom.id == room_id,
            DecisionRoom.is_active == True
        ).first()
        
        if not room:
            raise HTTPException(status_code=404, detail="Active room not found")
        
        # 验证参与者存在
        participant = db.query(RoomParticipant).filter(
            RoomParticipant.id == vote_data.participant_id,
            RoomParticipant.room_id == room_id
        ).first()
        
        if not participant:
            raise HTTPException(status_code=404, detail="Participant not found in room")
        
        # 验证餐厅存在
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == vote_data.restaurant_id
        ).first()
        
        if not restaurant:
            raise HTTPException(status_code=404, detail="Restaurant not found")
        
        # 检查是否已经投过票
        existing_vote = db.query(RoomVote).filter(
            RoomVote.room_id == room_id,
            RoomVote.participant_id == vote_data.participant_id,
            RoomVote.restaurant_id == vote_data.restaurant_id
        ).first()
        
        if existing_vote:
            # 更新投票
            existing_vote.vote_type = vote_data.vote_type
            existing_vote.weight = vote_data.weight
            vote = existing_vote
        else:
            # 创建新投票
            vote = RoomVote(
                room_id=room_id,
                participant_id=vote_data.participant_id,
                restaurant_id=vote_data.restaurant_id,
                vote_type=vote_data.vote_type,
                weight=vote_data.weight
            )
            db.add(vote)
        
        db.commit()
        db.refresh(vote)
        
        return vote
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to submit vote: {str(e)}")

@router.post("/rooms/{room_id}/recommendations", response_model=List[RoomRecommendationResponse])
async def get_room_recommendations(
    room_id: int,
    request: RoomRecommendationRequest,
    db: Session = Depends(get_db)
):
    """获取多人决策的推荐结果"""
    try:
        # 验证房间存在且活跃
        room = db.query(DecisionRoom).filter(
            DecisionRoom.id == room_id,
            DecisionRoom.is_active == True
        ).first()
        
        if not room:
            raise HTTPException(status_code=404, detail="Active room not found")
        
        # 获取所有投票
        votes = db.query(RoomVote).filter(
            RoomVote.room_id == room_id
        ).all()
        
        # 统计每个餐厅的投票情况
        restaurant_votes = {}
        for vote in votes:
            restaurant_id = vote.restaurant_id
            if restaurant_id not in restaurant_votes:
                restaurant_votes[restaurant_id] = {'like': 0, 'dislike': 0, 'skip': 0}
            restaurant_votes[restaurant_id][vote.vote_type] += 1
        
        # 计算每个餐厅的得分
        scored_restaurants = []
        for restaurant_id, votes in restaurant_votes.items():
            # 计算得分：喜欢票 - 不喜欢票
            score = votes['like'] - votes['dislike']
            
            # 获取餐厅名称
            restaurant = db.query(Restaurant).filter(
                Restaurant.id == restaurant_id
            ).first()
            
            if restaurant:
                scored_restaurants.append({
                    'restaurant_id': restaurant_id,
                    'restaurant_name': restaurant.name,
                    'votes': votes,
                    'score': score
                })
        
        # 按得分排序
        scored_restaurants.sort(key=lambda x: x['score'], reverse=True)
        
        # 限制返回数量
        limit = request.limit or 5
        result = [
            RoomRecommendationResponse(**restaurant)
            for restaurant in scored_restaurants[:limit]
        ]
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")

@router.get("/rooms/{room_code}/info")
async def get_room_info(
    room_code: str,
    db: Session = Depends(get_db)
):
    """获取房间信息"""
    try:
        # 查找房间
        room = db.query(DecisionRoom).filter(
            DecisionRoom.room_code == room_code,
            DecisionRoom.is_active == True
        ).first()
        
        if not room:
            raise HTTPException(status_code=404, detail="Room not found or expired")
        
        # 检查是否已经过期
        if room.expires_at < datetime.now():
            room.is_active = False
            db.commit()
            raise HTTPException(status_code=400, detail="Room has expired")
        
        # 获取参与者
        participants = db.query(RoomParticipant).filter(
            RoomParticipant.room_id == room.id
        ).all()
        
        return {
            "room": DecisionRoomResponse.from_orm(room),
            "participants": [RoomParticipantResponse.from_orm(p) for p in participants]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get room info: {str(e)}")