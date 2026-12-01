from datetime import datetime
from flask_login import UserMixin
from . import db


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(150))
    email = db.Column(db.String(150), unique=True)
    role_id = db.Column(db.Integer, default=2)  # 1 = Администратор
    is_active = db.Column(db.Boolean, default=True)
    password_hash = db.Column(db.String(255), nullable=False)

    def get_id(self):
        return str(self.id)


class Airline(db.Model):
    __tablename__ = "airlines"
    id = db.Column(db.Integer, primary_key=True)
    iata_code = db.Column(db.String(2), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    country = db.Column(db.String(80), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    flights = db.relationship("Flight", backref="airline", lazy="select")


class Flight(db.Model):
    __tablename__ = "flights"
    id = db.Column(db.Integer, primary_key=True)
    flight_number = db.Column(db.String(16), nullable=False, index=True)
    airline_id = db.Column(db.Integer, db.ForeignKey("airlines.id"), nullable=False)
    origin_iata = db.Column(db.String(3), nullable=False)
    dest_iata = db.Column(db.String(3), nullable=False)
    departure_at = db.Column(db.DateTime, nullable=False)
    arrival_at = db.Column(db.DateTime, nullable=False)
    total_seats = db.Column(db.Integer, nullable=False, default=160)
    status = db.Column(db.String(20), nullable=False, default="scheduled")
    tariffs = db.relationship("Tariff", backref="flight", cascade="all, delete-orphan")


class Tariff(db.Model):
    __tablename__ = "tariffs"
    id = db.Column(db.Integer, primary_key=True)
    flight_id = db.Column(db.Integer, db.ForeignKey("flights.id"), nullable=False)
    cabin_class = db.Column(db.String(20), nullable=False)  # Economy / Business
    price = db.Column(db.Numeric(10, 2), nullable=False)
    baggage_kg = db.Column(db.Integer, default=23)
    is_refundable = db.Column(db.Boolean, default=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Booking(db.Model):
    __tablename__ = "bookings"
    id = db.Column(db.Integer, primary_key=True)
    booking_code = db.Column(db.String(10), unique=True, nullable=False)
    flight_id = db.Column(db.Integer, db.ForeignKey("flights.id"), nullable=False)
    tariff_id = db.Column(db.Integer, db.ForeignKey("tariffs.id"), nullable=False)
    passenger_name = db.Column(db.String(150), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default="confirmed")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # CREATE / UPDATE / DELETE
    entity_type = db.Column(db.String(50), nullable=False)
    entity_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    admin = db.relationship("User", backref="audit_logs", lazy="select")
