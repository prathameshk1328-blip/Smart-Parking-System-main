from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mobile = db.Column(db.String(20), nullable=False)
    vehicle_no = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship("Booking", backref="user", lazy=True)

class ParkingSlot(db.Model):
    __tablename__ = "slots"
    id = db.Column(db.Integer, primary_key=True)
    slot_number = db.Column(db.String(10), unique=True, nullable=False)
    status = db.Column(db.String(20), default="Available", nullable=False)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship("Booking", backref="slot", lazy=True)
    vehicles = db.relationship("Vehicle", backref="slot", lazy=True)

class Booking(db.Model):
    __tablename__ = "bookings"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("slots.id"), nullable=False)
    vehicle_number = db.Column(db.String(20), nullable=False)
    booking_time = db.Column(db.DateTime, default=datetime.utcnow)
    booking_date = db.Column(db.Date, nullable=False)
    booking_time_slot = db.Column(db.String(10), nullable=False)
    estimated_duration_hours = db.Column(db.Integer, default=1, nullable=False)
    estimated_cost = db.Column(db.Integer, nullable=True)
    status = db.Column(db.String(20), default="Active", nullable=False)

class Vehicle(db.Model):
    __tablename__ = "vehicles"
    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20), nullable=False)
    entry_time = db.Column(db.DateTime, nullable=False)
    exit_time = db.Column(db.DateTime)
    slot_id = db.Column(db.Integer, db.ForeignKey("slots.id"), nullable=False)
    fee = db.Column(db.Integer)

class ContactMessage(db.Model):
    __tablename__ = "contact_messages"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

class Log(db.Model):
    __tablename__ = "logs"
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
