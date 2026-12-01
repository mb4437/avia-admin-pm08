from datetime import datetime
from functools import wraps
from flask import render_template, request, redirect, url_for, flash, abort
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func
from werkzeug.security import check_password_hash

from . import admin_bp, db, login_manager
from .models import User, Airline, Flight, Tariff, Booking, AuditLog
from .forms import LoginForm, AirlineForm, TariffForm


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def verify_password(stored: str, provided: str) -> bool:
    if not stored:
        return False
    if stored.startswith("pbkdf2:") or stored.count("$") >= 2:
        try:
            return check_password_hash(stored, provided)
        except Exception:
            return False
    return stored == provided


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role_id != 1:
            abort(403)
        return fn(*args, **kwargs)
    return wrapper


def log_admin_action(action: str, entity_type: str, entity_id: int, details: str):
    entry = AuditLog(
        admin_id=current_user.id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    )
    db.session.add(entry)
    db.session.commit()


@admin_bp.route("/")
@login_required
@admin_required
def index():
    return redirect(url_for("admin.flights_list"))


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.flights_list"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(login=form.login.data).first()
        if user and user.is_active and verify_password(user.password_hash, form.password.data):
            login_user(user, remember=form.remember.data)
            flash("Добро пожаловать в панель администратора!", "success")
            return redirect(url_for("admin.flights_list"))
        flash("Неверный логин или пароль.", "error")
    return render_template("login.html", form=form)


@admin_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Вы вышли из системы.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/airlines", methods=["GET", "POST"])
@login_required
@admin_required
def airlines_list():
    form = AirlineForm()
    if form.validate_on_submit():
        airline = Airline(
            iata_code=form.iata_code.data.upper(),
            name=form.name.data.strip(),
            country=form.country.data.strip(),
            is_active=form.is_active.data,
        )
        db.session.add(airline)
        db.session.commit()
        log_admin_action("CREATE", "Airline", airline.id, f"Добавлена авиакомпания {airline.name} ({airline.iata_code})")
        flash("Авиакомпания добавлена.", "success")
        return redirect(url_for("admin.airlines_list"))
    airlines = Airline.query.order_by(Airline.name.asc()).all()
    return render_template("admin/airlines_list.html", form=form, airlines=airlines)


@admin_bp.route("/flights")
@login_required
@admin_required
def flights_list():
    page = max(1, int(request.args.get("page", 1)))
    q = Flight.query.join(Airline)
    search = request.args.get("q", "").strip()
    airline_id = request.args.get("airline_id", "").strip()
    status = request.args.get("status", "").strip()

    if search:
        like = f"%{search}%"
        q = q.filter(
            (Flight.flight_number.ilike(like))
            | (Flight.origin_iata.ilike(like))
            | (Flight.dest_iata.ilike(like))
        )
    if airline_id.isdigit():
        q = q.filter(Flight.airline_id == int(airline_id))
    if status in ("scheduled", "delayed", "cancelled"):
        q = q.filter(Flight.status == status)

    pagination = q.order_by(Flight.departure_at.asc()).paginate(page=page, per_page=20, error_out=False)
    airlines = Airline.query.order_by(Airline.name.asc()).all()
    return render_template(
        "admin/flights_list.html",
        pagination=pagination,
        flights=pagination.items,
        airlines=airlines,
    )


@admin_bp.route("/flights/<int:flight_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_flight(flight_id):
    flight = db.session.get(Flight, flight_id)
    if not flight:
        abort(404)
    number = flight.flight_number
    db.session.delete(flight)
    db.session.commit()
    log_admin_action("DELETE", "Flight", flight_id, f"Удалён рейс {number}")
    flash(f"Рейс {number} удалён.", "success")
    return redirect(url_for("admin.flights_list"))


@admin_bp.route("/tariffs", methods=["GET", "POST"])
@login_required
@admin_required
def tariffs_list():
    form = TariffForm()
    flights = Flight.query.order_by(Flight.flight_number.asc()).all()
    form.flight_id.choices = [(f.id, f"{f.flight_number} ({f.origin_iata} -> {f.dest_iata})") for f in flights]

    if form.validate_on_submit():
        flight_id = form.flight_id.data
        tariff = Tariff.query.filter_by(flight_id=flight_id, cabin_class=form.cabin_class.data).first()
        old_price = tariff.price if tariff else None
        if not tariff:
            tariff = Tariff(flight_id=flight_id, cabin_class=form.cabin_class.data)
            db.session.add(tariff)
        tariff.price = form.price.data
        tariff.baggage_kg = form.baggage_kg.data
        tariff.is_refundable = form.is_refundable.data
        db.session.commit()
        log_admin_action(
            "UPDATE",
            "Tariff",
            tariff.id,
            f"Рейс #{flight_id} ({tariff.cabin_class}): {old_price} -> {tariff.price}",
        )
        flash("Тариф успешно обновлён и записан в журнал аудита.", "success")
        return redirect(url_for("admin.tariffs_list"))

    tariffs = Tariff.query.join(Flight).order_by(Tariff.id.asc()).all()
    return render_template("admin/tariffs_list.html", form=form, tariffs=tariffs)


@admin_bp.route("/reports")
@login_required
@admin_required
def reports():
    date_from = request.args.get("date_from", "").strip()
    date_to = request.args.get("date_to", "").strip()
    airline_id = request.args.get("airline_id", "").strip()

    q = Booking.query.join(Flight)
    if date_from:
        try:
            q = q.filter(Booking.created_at >= datetime.strptime(date_from, "%Y-%m-%d"))
        except ValueError:
            pass
    if date_to:
        try:
            q = q.filter(Booking.created_at <= datetime.strptime(date_to, "%Y-%m-%d"))
        except ValueError:
            pass
    if airline_id.isdigit():
        q = q.filter(Flight.airline_id == int(airline_id))

    total_bookings = q.count()
    total_revenue = q.with_entities(func.coalesce(func.sum(Booking.total_amount), 0)).scalar()
    active_flights = Flight.query.filter_by(status="scheduled").count()
    recent_logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(10).all()
    airlines = Airline.query.order_by(Airline.name.asc()).all()

    return render_template(
        "admin/reports.html",
        total_bookings=total_bookings,
        total_revenue=total_revenue,
        active_flights=active_flights,
        recent_logs=recent_logs,
        airlines=airlines,
    )


@admin_bp.route("/audit")
@login_required
@admin_required
def audit_logs():
    page = max(1, int(request.args.get("page", 1)))
    pagination = AuditLog.query.order_by(AuditLog.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template("admin/audit_logs.html", pagination=pagination, logs=pagination.items)
