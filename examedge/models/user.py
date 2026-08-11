from models import db
from flask_login import UserMixin

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    class_level = db.Column(db.Integer, nullable=True) # e.g., 10 or 12
    is_admin = db.Column(db.Boolean, default=False)
    
    # Password Reset-க்கான புதிய Security Columns
    security_question = db.Column(db.String(255), nullable=True)
    security_answer = db.Column(db.String(255), nullable=True)
    
    results = db.relationship('Result', backref='student', lazy=True)