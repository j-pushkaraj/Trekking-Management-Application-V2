from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Enum
from sqlalchemy.orm import relationship

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    role = db.Column(db.String, nullable=False, default='user')
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    assigned_treks = relationship('Trek', backref='staff', lazy=True)
    phone_number = db.Column(db.String(20), nullable=True)

difficulty_options = ('Easy', 'Moderate', 'Hard', 'Very Hard')

class Trek(db.Model):
    __tablename__ = 'trek'
    trek_id = db.Column(db.Integer, primary_key=True)
    trek_name = db.Column(db.String(100), nullable=False)
    trek_location = db.Column(db.String(100), nullable=False)
    trek_difficulty = db.Column(Enum(*difficulty_options), nullable=False, default='Moderate')
    trek_duration = db.Column(db.String(100), nullable=False, default='1 day')
    trek_description = db.Column(db.String(500), nullable=False)
    trek_available_slots = db.Column(db.Integer, nullable=False, default=0)
    trek_status = db.Column(db.String(100), nullable=False, default='Available')
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=True)
    bookings = relationship('Booking', backref='trek', lazy=True, cascade="all, delete-orphan")


booking_status_options = ('Pending', 'Confirmed', 'Cancelled')

class Booking(db.Model):
    __tablename__ = 'booking'
    booking_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey('trek.trek_id'), nullable=False)
    booking_status = db.Column(Enum(*booking_status_options), nullable=False, default='Pending')
    booking_date = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())