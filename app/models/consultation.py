from datetime import datetime
from app.models.user import db
from flask_sqlalchemy import SQLAlchemy
# Use the same db instance
db = SQLAlchemy()

class Consultation(db.Model):
    __tablename__ = 'consultations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='in_progress')
    
    # Relationships
    questions = db.relationship('Question', backref='consultation', lazy='dynamic')
    diagnosis = db.relationship('Diagnosis', backref='consultation', uselist=False)

class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    consultation_id = db.Column(db.Integer, db.ForeignKey('consultations.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20), nullable=False)  # yes_no, multiple_choice, text
    answer = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Diagnosis(db.Model):
    __tablename__ = 'diagnoses'
    
    id = db.Column(db.Integer, primary_key=True)
    consultation_id = db.Column(db.Integer, db.ForeignKey('consultations.id'), nullable=False)
    summary = db.Column(db.Text, nullable=False)
    potential_conditions = db.Column(db.JSON)
    recommended_tests = db.Column(db.JSON)
    estimated_costs = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
