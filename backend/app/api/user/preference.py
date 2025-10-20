from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.user import User
from app.models.preference import Preference, Dislike
from app import db

bp = Blueprint('preference', __name__, url_prefix='/api/user/preferences')

@bp.route('', methods=['GET'])
@jwt_required()
def get_preferences():
    """获取用户偏好列表"""
    current_user_id = get_jwt_identity()
    
    preferences = Preference.query.filter_by(user_id=current_user_id).all()
    
    return jsonify([{
        'id': pref.id,
        'name': pref.name,
        'weight': pref.weight,
        'description': pref.description,
        'enabled': pref.enabled
    } for pref in preferences])

@bp.route('', methods=['POST'])
@jwt_required()
def create_preference():
    """创建用户偏好"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    try:
        preference = Preference(
            user_id=current_user_id,
            name=data['name'],
            weight=data.get('weight', 3),
            description=data.get('description', ''),
            enabled=data.get('enabled', True)
        )
        db.session.add(preference)
        db.session.commit()
        
        return jsonify({
            'id': preference.id,
            'name': preference.name,
            'weight': preference.weight,
            'description': preference.description,
            'enabled': preference.enabled
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '创建偏好失败'}), 500

@bp.route('/<int:preference_id>', methods=['GET'])
@jwt_required()
def get_preference(preference_id):
    """获取偏好详情"""
    current_user_id = get_jwt_identity()
    
    preference = Preference.query.filter_by(
        id=preference_id,
        user_id=current_user_id
    ).first_or_404()
    
    return jsonify({
        'id': preference.id,
        'name': preference.name,
        'weight': preference.weight,
        'description': preference.description,
        'enabled': preference.enabled
    })

@bp.route('/<int:preference_id>', methods=['PUT'])
@jwt_required()
def update_preference(preference_id):
    """更新用户偏好"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    preference = Preference.query.filter_by(
        id=preference_id,
        user_id=current_user_id
    ).first_or_404()
    
    try:
        preference.name = data.get('name', preference.name)
        preference.weight = data.get('weight', preference.weight)
        preference.description = data.get('description', preference.description)
        preference.enabled = data.get('enabled', preference.enabled)
        
        db.session.commit()
        
        return jsonify({
            'id': preference.id,
            'name': preference.name,
            'weight': preference.weight,
            'description': preference.description,
            'enabled': preference.enabled
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '更新偏好失败'}), 500

@bp.route('/<int:preference_id>', methods=['DELETE'])
@jwt_required()
def delete_preference(preference_id):
    """删除用户偏好"""
    current_user_id = get_jwt_identity()
    
    preference = Preference.query.filter_by(
        id=preference_id,
        user_id=current_user_id
    ).first_or_404()
    
    try:
        db.session.delete(preference)
        db.session.commit()
        return jsonify({'message': '偏好已删除'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '删除偏好失败'}), 500

# 禁忌管理 API
dislike_bp = Blueprint('dislike', __name__, url_prefix='/api/user/dislikes')

@dislike_bp.route('', methods=['GET'])
@jwt_required()
def get_dislikes():
    """获取用户禁忌列表"""
    current_user_id = get_jwt_identity()
    
    dislikes = Dislike.query.filter_by(user_id=current_user_id).all()
    
    return jsonify([{
        'id': dislike.id,
        'name': dislike.name,
        'weight': dislike.weight,
        'description': dislike.description,
        'enabled': dislike.enabled
    } for dislike in dislikes])

@dislike_bp.route('', methods=['POST'])
@jwt_required()
def create_dislike():
    """创建用户禁忌"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    try:
        dislike = Dislike(
            user_id=current_user_id,
            name=data['name'],
            weight=data.get('weight', 3),
            description=data.get('description', ''),
            enabled=data.get('enabled', True)
        )
        db.session.add(dislike)
        db.session.commit()
        
        return jsonify({
            'id': dislike.id,
            'name': dislike.name,
            'weight': dislike.weight,
            'description': dislike.description,
            'enabled': dislike.enabled
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '创建禁忌失败'}), 500

@dislike_bp.route('/<int:dislike_id>', methods=['GET'])
@jwt_required()
def get_dislike(dislike_id):
    """获取禁忌详情"""
    current_user_id = get_jwt_identity()
    
    dislike = Dislike.query.filter_by(
        id=dislike_id,
        user_id=current_user_id
    ).first_or_404()
    
    return jsonify({
        'id': dislike.id,
        'name': dislike.name,
        'weight': dislike.weight,
        'description': dislike.description,
        'enabled': dislike.enabled
    })

@dislike_bp.route('/<int:dislike_id>', methods=['PUT'])
@jwt_required()
def update_dislike(dislike_id):
    """更新用户禁忌"""
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    dislike = Dislike.query.filter_by(
        id=dislike_id,
        user_id=current_user_id
    ).first_or_404()
    
    try:
        dislike.name = data.get('name', dislike.name)
        dislike.weight = data.get('weight', dislike.weight)
        dislike.description = data.get('description', dislike.description)
        dislike.enabled = data.get('enabled', dislike.enabled)
        
        db.session.commit()
        
        return jsonify({
            'id': dislike.id,
            'name': dislike.name,
            'weight': dislike.weight,
            'description': dislike.description,
            'enabled': dislike.enabled
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '更新禁忌失败'}), 500

@dislike_bp.route('/<int:dislike_id>', methods=['DELETE'])
@jwt_required()
def delete_dislike(dislike_id):
    """删除用户禁忌"""
    current_user_id = get_jwt_identity()
    
    dislike = Dislike.query.filter_by(
        id=dislike_id,
        user_id=current_user_id
    ).first_or_404()
    
    try:
        db.session.delete(dislike)
        db.session.commit()
        return jsonify({'message': '禁忌已删除'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '删除禁忌失败'}), 500 