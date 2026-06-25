from datetime import date, datetime
from functools import wraps

from flask import (Flask, flash, jsonify, redirect, render_template, request, session,
                   url_for)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, text
from sqlalchemy.exc import OperationalError

from config import Config
from iot_client import IoTClient
from models import (Booking, ContactMessage, Log, ParkingSlot, User, Vehicle, db)
from utils import (build_dashboard_payload, calculate_fee, hash_password,
                   verify_password)

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = app.config["SECRET_KEY"]

db.init_app(app)
iot_client = IoTClient(app.config)


def log_action(action):
    log_entry = Log(action=action)
    db.session.add(log_entry)
    db.session.commit()


def seed_slots():
    if ParkingSlot.query.count() == 0:
        for i in range(1, 51):
            slot = ParkingSlot(slot_number=f"A{i}", status="Available")
            db.session.add(slot)
        db.session.commit()
        log_action("Seeded parking slots")


def ensure_booking_schema():
    inspector = db.inspect(db.engine)
    if not inspector.has_table("bookings"):
        return

    with db.engine.connect() as conn:
        result = conn.execute(text("PRAGMA table_info(bookings)"))
        existing_columns = [col[1] for col in result.fetchall()]
    with db.engine.begin() as conn:
        if "estimated_duration_hours" not in existing_columns:
            conn.execute(text("ALTER TABLE bookings ADD COLUMN estimated_duration_hours INTEGER DEFAULT 1"))
        if "estimated_cost" not in existing_columns:
            conn.execute(text("ALTER TABLE bookings ADD COLUMN estimated_cost INTEGER"))


def initialize_application():
    with app.app_context():
        try:
            db.create_all()
            ensure_booking_schema()
            seed_slots()
        except OperationalError as exc:
            app.logger.warning("Database init failed, switching to SQLite fallback: %s", exc)
            app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///smart_parking.db"
            db.engine.dispose()
            db.create_all()
            ensure_booking_schema()
            seed_slots()


initialize_application()


def current_user():
    user_id = session.get("user_id")
    return User.query.get(user_id) if user_id else None


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not current_user():
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


@app.route("/")
def home():
    slots = ParkingSlot.query.order_by(ParkingSlot.slot_number).all()
    total_entries = Vehicle.query.count()
    total_exits = Vehicle.query.filter(Vehicle.exit_time.isnot(None)).count()
    stats = build_dashboard_payload(slots, total_entries, total_exits)["summary"]
    return render_template("home.html", stats=stats)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        user = User.query.filter(User.email.ilike(email)).first()
        if user and verify_password(password, user.password_hash):
            session["user_id"] = user.id
            session["role"] = user.role
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid credentials.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("home"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        mobile = request.form.get("mobile", "").strip()
        vehicle_no = request.form.get("vehicle_no", "").strip().upper()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        if User.query.filter(User.email.ilike(email)).first():
            flash("Email already registered.", "warning")
            return render_template("register.html")

        user = User(
            name=name,
            email=email,
            mobile=mobile,
            vehicle_no=vehicle_no,
            password_hash=hash_password(password)
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful. Please login.", "success")
        log_action(f"New user registered: {email}")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/dashboard")
@login_required
def dashboard():
    slots = ParkingSlot.query.order_by(ParkingSlot.slot_number).all()
    total_entries = Vehicle.query.count()
    total_exits = Vehicle.query.filter(Vehicle.exit_time.isnot(None)).count()
    cards = build_dashboard_payload(slots, total_entries, total_exits)["summary"]
    labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cards["entry_labels"] = labels
    cards["entry_values"] = [12, 18, 24, 20, 34, 28, 30]
    cards["revenue_labels"] = labels
    cards["revenue_values"] = [120, 190, 240, 200, 340, 300, 360]
    return render_template("dashboard.html", cards=cards)


@app.route("/slots")
def slots():
    filter_status = request.args.get("filter", "All")
    query = ParkingSlot.query.order_by(ParkingSlot.slot_number)
    if filter_status != "All":
        query = query.filter_by(status=filter_status)
    slots = query.all()
    return render_template("parking_slots.html", slots=slots, filter_status=filter_status)


@app.route("/book-slot", methods=["GET", "POST"])
@login_required
def book_slot():
    available_slots = ParkingSlot.query.filter_by(status="Available").order_by(ParkingSlot.slot_number).all()
    if request.method == "POST":
        slot_id = int(request.form.get("slot"))
        booking_date = request.form.get("date")
        booking_time_slot = request.form.get("time")
        vehicle_number = request.form.get("vehicle_number")
        duration_hours = int(request.form.get("duration", 1))

        slot = ParkingSlot.query.filter_by(id=slot_id, status="Available").first()
        if not slot:
            flash("Slot not available.", "warning")
            return redirect(url_for("book_slot"))

        estimated_cost = 20 + max(0, duration_hours - 1) * 10

        booking = Booking(
            user_id=current_user().id,
            slot_id=slot.id,
            vehicle_number=vehicle_number,
            booking_date=date.fromisoformat(booking_date),
            booking_time_slot=booking_time_slot,
            estimated_duration_hours=duration_hours,
            estimated_cost=estimated_cost,
            status="Active"
        )
        slot.status = "Reserved"
        slot.last_updated = datetime.utcnow()
        db.session.add(booking)
        db.session.commit()

        payload = build_dashboard_payload(ParkingSlot.query.order_by(ParkingSlot.slot_number).all(), Vehicle.query.count(), Vehicle.query.filter(Vehicle.exit_time.isnot(None)).count())
        iot_client.publish_status(payload)
        flash(f"Slot booked successfully. Estimated cost: ₹{estimated_cost}", "success")
        log_action(f"Slot {slot.slot_number} booked by user {current_user().email}")
        return redirect(url_for("my_bookings"))

    return render_template("book_parking.html", slots=available_slots)


@app.route("/my-bookings")
@login_required
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user().id).order_by(Booking.booking_time.desc()).all()
    return render_template("my_bookings.html", bookings=bookings)


@app.route("/view-booking/<int:booking_id>")
@login_required
def view_booking(booking_id):
    booking = Booking.query.filter_by(id=booking_id, user_id=current_user().id).first()
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("my_bookings"))
    return render_template("booking_details.html", booking=booking)


@app.route("/cancel-booking/<int:booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    booking = Booking.query.filter_by(id=booking_id, user_id=current_user().id, status="Active").first()
    if not booking:
        flash("Booking not found or already canceled.", "warning")
        return redirect(url_for("my_bookings"))

    booking.status = "Canceled"
    booking.slot.status = "Available"
    booking.slot.last_updated = datetime.utcnow()
    db.session.commit()

    payload = build_dashboard_payload(ParkingSlot.query.order_by(ParkingSlot.slot_number).all(), Vehicle.query.count(), Vehicle.query.filter(Vehicle.exit_time.isnot(None)).count())
    iot_client.publish_status(payload)
    flash("Booking canceled successfully.", "success")
    log_action(f"Booking canceled: {booking.id}")
    return redirect(url_for("my_bookings"))


@app.route("/vehicle-entry", methods=["GET", "POST"])
def vehicle_entry():
    result = None
    available_slot = ParkingSlot.query.filter_by(status="Available").order_by(ParkingSlot.slot_number).first()
    if request.method == "POST":
        vehicle_number = request.form.get("vehicle_number")
        slot = available_slot
        if not slot:
            flash("Parking full.", "danger")
            return render_template("vehicle_entry.html", result=None)

        slot.status = "Occupied"
        slot.last_updated = datetime.utcnow()
        vehicle = Vehicle(vehicle_number=vehicle_number, entry_time=datetime.utcnow(), slot_id=slot.id)
        db.session.add(vehicle)
        db.session.commit()

        payload = build_dashboard_payload(ParkingSlot.query.order_by(ParkingSlot.slot_number).all(), Vehicle.query.count(), Vehicle.query.filter(Vehicle.exit_time.isnot(None)).count())
        iot_client.publish_status(payload)
        result = {"gate": "Opened", "slot": slot.slot_number}
        log_action(f"Vehicle {vehicle_number} entered slot {slot.slot_number}")

    return render_template("vehicle_entry.html", result=result, available_slot=available_slot)


@app.route("/vehicle-exit", methods=["GET", "POST"])
def vehicle_exit():
    result = None
    if request.method == "POST":
        vehicle_number = request.form.get("vehicle_number")
        vehicle = Vehicle.query.filter_by(vehicle_number=vehicle_number, exit_time=None).first()
        if not vehicle:
            flash("Active vehicle not found.", "warning")
            return render_template("vehicle_exit.html", result=None)

        exit_time = datetime.utcnow()
        fee = calculate_fee(vehicle.entry_time, exit_time)
        vehicle.exit_time = exit_time
        vehicle.fee = fee
        vehicle.slot.status = "Available"
        vehicle.slot.last_updated = datetime.utcnow()
        db.session.commit()

        payload = build_dashboard_payload(ParkingSlot.query.order_by(ParkingSlot.slot_number).all(), Vehicle.query.count(), Vehicle.query.filter(Vehicle.exit_time.isnot(None)).count())
        iot_client.publish_status(payload)
        result = {"fee": fee, "gate": "Opened"}
        log_action(f"Vehicle {vehicle_number} exited slot {vehicle.slot.slot_number} fee ₹{fee}")

    return render_template("vehicle_exit.html", result=result)


@app.route("/payment")
def payment():
    return render_template("payment.html")


@app.route("/reports")
@login_required
def reports():
    daily_entries = Vehicle.query.filter(func.date(Vehicle.entry_time) == date.today()).count()
    daily_exits = Vehicle.query.filter(func.date(Vehicle.exit_time) == date.today()).count()
    revenue = db.session.query(func.sum(Vehicle.fee)).scalar() or 0
    usage = ParkingSlot.query.filter(ParkingSlot.status == "Occupied").count()
    total_slots = ParkingSlot.query.count()
    usage_rate = int((usage / total_slots) * 100) if total_slots else 0
    return render_template("reports.html", daily_entries=daily_entries, daily_exits=daily_exits, revenue=revenue, usage_rate=usage_rate)


@app.route("/admin")
@login_required
def admin():
    if session.get("role") != "admin":
        flash("Admin access required.", "danger")
        return redirect(url_for("dashboard"))

    users = User.query.order_by(User.created_at.desc()).all()
    bookings = Booking.query.order_by(Booking.booking_time.desc()).all()
    slots = ParkingSlot.query.order_by(ParkingSlot.slot_number).all()
    return render_template("admin_panel.html", users=users, bookings=bookings, slots=slots)


@app.route("/notifications")
@login_required
def notifications_page():
    messages = [log.action for log in Log.query.order_by(Log.timestamp.desc()).limit(20).all()]
    return render_template("notifications.html", notifications=messages)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        message = request.form.get("message")
        contact_message = ContactMessage(name=name, email=email, message=message)
        db.session.add(contact_message)
        db.session.commit()
        flash("Message sent successfully.", "success")
        log_action(f"Contact message submitted by {email}")
        return redirect(url_for("contact"))
    return render_template("contact.html")


@app.route("/api/slots")
def api_slots():
    slots = ParkingSlot.query.order_by(ParkingSlot.slot_number).all()
    data = [{"slot_number": slot.slot_number, "status": slot.status} for slot in slots]
    return {"slots": data}


@app.route("/api/bookings")
def api_bookings():
    bookings = Booking.query.order_by(Booking.booking_time.desc()).all()
    data = [
        {
            "id": booking.id,
            "slot_number": booking.slot.slot_number,
            "vehicle_number": booking.vehicle_number,
            "status": booking.status,
            "booking_date": booking.booking_date.isoformat(),
            "booking_time_slot": booking.booking_time_slot
        }
        for booking in bookings
    ]
    return {"bookings": data}


if __name__ == "__main__":
    app.run(debug=True)
