# from app.models.user import db
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
# Use the same db instance
db = SQLAlchemy()

class MedicalTest(db.Model):
    __tablename__ = 'medical_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    test_name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    average_cost = db.Column(db.Float, nullable=False)
    cost_range_min = db.Column(db.Float)
    cost_range_max = db.Column(db.Float)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
