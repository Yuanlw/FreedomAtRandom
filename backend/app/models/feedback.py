from app import db
from datetime import datetime

class Feedback(db.Model):
    __tablename__ = 'feedbacks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id', ondelete='SET NULL'))
    cuisine_type = db.Column(db.String(50))
    rating = db.Column(db.Float, nullable=False)
    price_rating = db.Column(db.Integer)
    service_rating = db.Column(db.Integer)
    environment_rating = db.Column(db.Integer)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    user = db.relationship('User', backref=db.backref('feedbacks', lazy=True))
    restaurant = db.relationship('Restaurant', backref=db.backref('feedbacks', lazy=True))
    
    def __repr__(self):
        return f'<Feedback {self.id} from User {self.user_id} for Restaurant {self.restaurant_id}>' 