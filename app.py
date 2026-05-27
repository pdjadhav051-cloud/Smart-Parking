"""
Smart Parking Management System
Flask + MySQL backend for Hubli and Dharwad parking.
"""

from datetime import datetime
import os
import re
import uuid

from flask import Flask, jsonify, make_response, redirect, render_template, request, session, url_for
import html
import sqlite3
import pymysql
from pymysql.cursors import DictCursor


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "smart-parking-demo-secret")

DB_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "localhost"),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", ""),
    "database": os.environ.get("MYSQL_DATABASE", "smart_parking"),
    "cursorclass": DictCursor,
    "autocommit": False,
}
SQLITE_DB_FILE = os.environ.get("SQLITE_DATABASE", "Ananya.db")
DB_DRIVER = "mysql"

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

VEHICLE_RE = re.compile(r"^[A-Z]{2}\s?-?\d{1,2}\s?-?[A-Z]{1,2}\s?-?\d{1,4}$")


PARKING_LOCATIONS = [
    ("h1", "City Center Mall Parking", "Near City Center, Mahatma Gandhi Road, Hubli", "Hubli", 20, 30, 4.5, "CCTV,Security,EV Charging,Lift", 15.3647, 75.1239),
    ("h2", "Hubli Railway Station Parking", "Railway Station Road, Hubli", "Hubli", 20, 25, 4.2, "CCTV,Security,Covered", 15.3522, 75.1389),
    ("h3", "Hubli Bus Stand Parking", "KSRTC Bus Stand, Hubli", "Hubli", 20, 20, 4.0, "CCTV,Security", 15.3489, 75.1298),
    ("h4", "Market Road Parking", "Market Road, Near Clock Tower, Hubli", "Hubli", 20, 15, 3.8, "Security,Open Parking", 15.3578, 75.1245),
    ("h5", "KIMS Hospital Area Parking", "Karnataka Institute of Medical Sciences, Hubli", "Hubli", 20, 20, 4.3, "CCTV,Security,Covered", 15.3712, 75.1156),
    ("h6", "Unkal Lake Parking", "Unkal Lake Road, Hubli", "Hubli", 20, 18, 4.4, "CCTV,Security,Open Parking", 15.3808, 75.1061),
    ("h7", "INOX Cinemas Parking", "INOX Cinemas, Gokul Road, Hubli", "Hubli", 20, 35, 4.6, "CCTV,Security,Cinema Parking,Covered", 15.3659, 75.1087),
    ("d1", "Dharwad Bus Stand Parking", "KSRTC Bus Stand, Dharwad", "Dharwad", 20, 20, 4.1, "CCTV,Security", 15.4587, 75.0078),
    ("d2", "Karnataka University Parking", "Karnataka University, Dharwad", "Dharwad", 20, 15, 4.7, "CCTV,Security,Large Area", 15.4678, 75.0234),
    ("d3", "Market Square Parking", "Market Square, Dharwad", "Dharwad", 20, 25, 3.9, "Security,Central Location", 15.4534, 75.0123),
    ("d4", "Court Area Parking", "District Court Complex, Dharwad", "Dharwad", 20, 15, 4.0, "CCTV,Security", 15.4612, 75.0198),
    ("d5", "Old Dharwad Parking", "Near Jagadguru Temple, Old Dharwad", "Dharwad", 20, 10, 3.7, "Security,Open Parking", 15.4456, 75.0089),
    ("d6", "SDM College Parking", "SDM College Road, Dharwad", "Dharwad", 20, 18, 4.3, "CCTV,Security,Student Area", 15.4582, 75.0211),
]


def normalize_sql(sql):
    if DB_DRIVER == "sqlite":
        return sql.replace("%s", "?")
    return sql


def get_db():
    if DB_DRIVER == "sqlite":
        conn = sqlite3.connect(SQLITE_DB_FILE)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    return pymysql.connect(**DB_CONFIG)


def execute(sql, params=None, fetchone=False, fetchall=False):
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(normalize_sql(sql), params or ())
        result = None
        if fetchone:
            result = cursor.fetchone()
        elif fetchall:
            result = cursor.fetchall()
        conn.commit()
        return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    global DB_DRIVER
    try:
        conn = pymysql.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            cursorclass=DictCursor,
            autocommit=False,
        )
        DB_DRIVER = "mysql"
    except pymysql.err.OperationalError:
        DB_DRIVER = "sqlite"
        conn = sqlite3.connect(SQLITE_DB_FILE)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")

    try:
        cursor = conn.cursor()
        if DB_DRIVER == "mysql":
            db_name = DB_CONFIG["database"].replace("`", "")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
            cursor.execute(f"USE `{db_name}`")
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    phone VARCHAR(20) NOT NULL,
                    email VARCHAR(120) NOT NULL UNIQUE,
                    password VARCHAR(100) NOT NULL,
                    vehicle_number VARCHAR(20),
                    role ENUM('user','admin') NOT NULL DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS parking_locations (
                    id VARCHAR(10) PRIMARY KEY,
                    name VARCHAR(160) NOT NULL,
                    address VARCHAR(255) NOT NULL,
                    city VARCHAR(60) NOT NULL,
                    total_slots INT NOT NULL,
                    price_per_hour INT NOT NULL,
                    rating DECIMAL(2,1) NOT NULL,
                    amenities VARCHAR(255) NOT NULL,
                    lat DECIMAL(10,6),
                    lng DECIMAL(10,6)
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS bookings (
                    id VARCHAR(12) PRIMARY KEY,
                    user_id INT NOT NULL,
                    location_id VARCHAR(10) NOT NULL,
                    slot_number INT,
                    vehicle_number VARCHAR(20) NOT NULL,
                    booking_date DATE NOT NULL,
                    booking_time TIME NOT NULL,
                    duration_hours INT NOT NULL,
                    price_per_hour INT NOT NULL,
                    total_price INT NOT NULL,
                    status ENUM('active','cancelled') NOT NULL DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (location_id) REFERENCES parking_locations(id)
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS user_operations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    operation VARCHAR(80) NOT NULL,
                    details TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
                )
                """
            )
            cursor.execute("SHOW COLUMNS FROM bookings LIKE 'slot_number'")
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE bookings ADD COLUMN slot_number INT NULL AFTER location_id")
            cursor.execute("UPDATE bookings SET slot_number = 1 WHERE slot_number IS NULL OR slot_number < 1")
            cursor.executemany(
                """
                INSERT INTO parking_locations
                (id, name, address, city, total_slots, price_per_hour, rating, amenities, lat, lng)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON DUPLICATE KEY UPDATE
                    name=VALUES(name), address=VALUES(address), city=VALUES(city),
                    total_slots=VALUES(total_slots), price_per_hour=VALUES(price_per_hour),
                    rating=VALUES(rating), amenities=VALUES(amenities), lat=VALUES(lat), lng=VALUES(lng)
                """,
                PARKING_LOCATIONS,
            )
            cursor.execute(
                """
                INSERT INTO users (name, phone, email, password, role)
                VALUES ('Administrator', '0000000000', %s, %s, 'admin')
                ON DUPLICATE KEY UPDATE password=VALUES(password), role='admin'
                """,
                (ADMIN_USERNAME, ADMIN_PASSWORD),
            )
        else:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL,
                    vehicle_number TEXT,
                    role TEXT NOT NULL DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS parking_locations (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    address TEXT NOT NULL,
                    city TEXT NOT NULL,
                    total_slots INTEGER NOT NULL,
                    price_per_hour INTEGER NOT NULL,
                    rating REAL NOT NULL,
                    amenities TEXT NOT NULL,
                    lat REAL,
                    lng REAL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS bookings (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    location_id TEXT NOT NULL,
                    slot_number INTEGER,
                    vehicle_number TEXT NOT NULL,
                    booking_date TEXT NOT NULL,
                    booking_time TEXT NOT NULL,
                    duration_hours INTEGER NOT NULL,
                    price_per_hour INTEGER NOT NULL,
                    total_price INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (location_id) REFERENCES parking_locations(id)
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS user_operations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    operation TEXT NOT NULL,
                    details TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
                )
                """
            )
            cursor.executemany(
                """
                INSERT OR REPLACE INTO parking_locations
                (id, name, address, city, total_slots, price_per_hour, rating, amenities, lat, lng)
                VALUES (?,?,?,?,?,?,?,?,?,?)
                """,
                PARKING_LOCATIONS,
            )
            cursor.execute(
                """
                INSERT INTO users (name, phone, email, password, role)
                SELECT ?,?,?,?,?
                WHERE NOT EXISTS (SELECT 1 FROM users WHERE email=?)
                """,
                ("Administrator", "0000000000", ADMIN_USERNAME, ADMIN_PASSWORD, "admin", ADMIN_USERNAME),
            )
            cursor.execute(
                "UPDATE users SET password=?, role='admin' WHERE email=?",
                (ADMIN_PASSWORD, ADMIN_USERNAME),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def log_operation(operation, details="", user_id=None):
    execute(
        "INSERT INTO user_operations (user_id, operation, details) VALUES (%s, %s, %s)",
        (user_id or session.get("user_id"), operation, details),
    )


def current_user():
    if not session.get("user_id"):
        return None
    row = execute("SELECT * FROM users WHERE id=%s", (session["user_id"],), fetchone=True)
    return dict(row) if row is not None else None


def login_required():
    return current_user() is not None


def admin_required():
    user = current_user()
    return bool(user and user.get("role") == "admin")


def serialize_location(row):
    row = dict(row)
    booked = int(row.pop("booked_slots"))
    booked_slot_numbers = row.pop("booked_slot_numbers", "") or ""
    total = int(row["total_slots"])
    row["booked_slots"] = booked
    row["available_slots"] = max(0, total - booked)
    row["booked_slot_numbers"] = [
        int(slot) for slot in str(booked_slot_numbers).split(",") if str(slot).strip().isdigit()
    ]
    row["slots"] = [
        {"number": slot, "status": "booked" if slot in row["booked_slot_numbers"] else "available"}
        for slot in range(1, total + 1)
    ]
    row["amenities"] = [item.strip() for item in row["amenities"].split(",") if item.strip()]
    row["rating"] = float(row["rating"])
    row["lat"] = float(row["lat"]) if row["lat"] is not None else None
    row["lng"] = float(row["lng"]) if row["lng"] is not None else None
    return row


def serialize_booking(row):
    if not row:
        return None
    row = dict(row)
    row["date"] = row["booking_date"].isoformat() if hasattr(row["booking_date"], "isoformat") else str(row["booking_date"])
    row["time"] = str(row["booking_time"])
    if row["time"].count(":") == 2:
        row["time"] = row["time"][:5]
    row["booking_date"] = row["date"]
    row["booking_time"] = row["time"]
    row["slot_number"] = int(row["slot_number"]) if row.get("slot_number") is not None else None
    row["created_at"] = row["created_at"].isoformat(sep=" ", timespec="minutes") if hasattr(row["created_at"], "isoformat") else str(row["created_at"])
    return row


def serialize_user(row):
    row = dict(row)
    row["created_at"] = row["created_at"].isoformat(sep=" ", timespec="minutes") if hasattr(row["created_at"], "isoformat") else str(row["created_at"])
    return row


def serialize_operation(row):
    row = dict(row)
    row["created_at"] = row["created_at"].isoformat(sep=" ", timespec="minutes") if hasattr(row["created_at"], "isoformat") else str(row["created_at"])
    return row


def validate_vehicle_number(raw):
    vehicle_number = re.sub(r"\s+", " ", (raw or "").strip().upper())
    if not VEHICLE_RE.match(vehicle_number):
        return None
    return vehicle_number


@app.before_request
def bootstrap_database():
    if not getattr(app, "_db_ready", False):
        try:
            init_db()
            app._db_ready = True
        except Exception as exc:
            error_message = html.escape(str(exc))
            if request.path.startswith("/api"):
                return jsonify({
                    "error": "Database initialization failed.",
                    "details": error_message,
                }), 503
            return make_response(
                f"<h1>Database connection failed</h1>"
                f"<p>{error_message}</p>"
                f"<p>If you are using MySQL root with a password, set <code>MYSQL_PASSWORD</code> in your environment before starting the app.</p>",
                503,
            )


@app.before_request
def before_request():
    return bootstrap_database()


@app.route("/favicon.ico")
def favicon():
    return "", 204

@app.route("/")
def index():
    if not login_required():
        return redirect(url_for("login"))
    if current_user().get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    return render_template("index.html", user=current_user())


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password),
            fetchone=True,
        )
        if user:
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            log_operation("login", f"{user['email']} logged in", user["id"])
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "index"))
        error = "Invalid email or password"
    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        vehicle_number = validate_vehicle_number(request.form.get("vehicle_number", ""))
        if not all([name, phone, email, password, vehicle_number]):
            error = "Fill all fields and enter a valid vehicle number like KA 25 AB 1234."
        else:
            try:
                execute(
                    """
                    INSERT INTO users (name, phone, email, password, vehicle_number)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (name, phone, email, password, vehicle_number),
                )
                user = execute("SELECT * FROM users WHERE email=%s", (email,), fetchone=True)
                log_operation("register", f"Registered user {email}", user["id"])
                return redirect(url_for("login"))
            except (pymysql.err.IntegrityError, sqlite3.IntegrityError):
                error = "This email is already registered."
    return render_template("register.html", error=error)


@app.route("/logout")
def logout():
    if session.get("user_id"):
        log_operation("logout", "User logged out")
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin")
def admin_dashboard():
    if not admin_required():
        return redirect(url_for("login"))
    return render_template("admin.html", user=current_user())


@app.route("/admin/users/<int:user_id>", methods=["POST"])
def update_user(user_id):
    if not admin_required():
        return redirect(url_for("login"))
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    vehicle_number = validate_vehicle_number(request.form.get("vehicle_number", "")) or ""
    execute(
        """
        UPDATE users SET name=%s, phone=%s, email=%s, password=%s, vehicle_number=%s
        WHERE id=%s AND role='user'
        """,
        (name, phone, email, password, vehicle_number, user_id),
    )
    log_operation("admin_update_user", f"Admin updated user id {user_id}")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id):
    if not admin_required():
        return redirect(url_for("login"))
    execute("DELETE FROM users WHERE id=%s AND role='user'", (user_id,))
    log_operation("admin_delete_user", f"Admin deleted user id {user_id}")
    return redirect(url_for("admin_dashboard"))


@app.route("/api/locations")
def get_locations():
    city = request.args.get("city", "Hubli")
    rows = execute(
        """
        SELECT l.*,
            COALESCE(SUM(CASE WHEN b.status='active' THEN 1 ELSE 0 END), 0) AS booked_slots,
            COALESCE(GROUP_CONCAT(CASE WHEN b.status='active' THEN b.slot_number END ORDER BY b.slot_number), '') AS booked_slot_numbers
        FROM parking_locations l
        LEFT JOIN bookings b ON b.location_id = l.id
        WHERE l.city=%s
        GROUP BY l.id
        ORDER BY l.id
        """,
        (city,),
        fetchall=True,
    )
    return jsonify([serialize_location(row) for row in rows])


@app.route("/api/book", methods=["POST"])
def create_booking():
    if not login_required():
        return jsonify({"error": "Login required"}), 401
    data = request.json or {}
    vehicle_number = validate_vehicle_number(data.get("vehicle_number"))
    if not vehicle_number:
        return jsonify({"error": "Vehicle number must be a real vehicle number, not a name. Example: KA 25 AB 1234"}), 400
    required = ["location_id", "slot_number", "date", "time", "duration_hours"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing required field: {field}"}), 400
    location = execute("SELECT * FROM parking_locations WHERE id=%s", (data["location_id"],), fetchone=True)
    if not location:
        return jsonify({"error": "Invalid location"}), 400
    try:
        slot_number = int(data["slot_number"])
    except (TypeError, ValueError):
        return jsonify({"error": "Please select a valid slot number"}), 400
    if slot_number < 1 or slot_number > int(location["total_slots"]):
        return jsonify({"error": "Selected slot is outside this parking place"}), 400
    booked = execute(
        "SELECT COUNT(*) AS count FROM bookings WHERE location_id=%s AND status='active'",
        (data["location_id"],),
        fetchone=True,
    )["count"]
    if booked >= location["total_slots"]:
        return jsonify({"error": "No slots available at this location"}), 400
    slot_taken = execute(
        """
        SELECT id FROM bookings
        WHERE location_id=%s AND slot_number=%s AND status='active'
        """,
        (data["location_id"], slot_number),
        fetchone=True,
    )
    if slot_taken:
        return jsonify({"error": f"Slot {slot_number} is already booked. Please select another slot."}), 400
    duration = int(data["duration_hours"])
    total_price = int(location["price_per_hour"]) * duration
    booking_id = str(uuid.uuid4())[:8].upper()
    execute(
        """
        INSERT INTO bookings
        (id, user_id, location_id, slot_number, vehicle_number, booking_date, booking_time, duration_hours, price_per_hour, total_price)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            booking_id,
            session["user_id"],
            data["location_id"],
            slot_number,
            vehicle_number,
            data["date"],
            data["time"],
            duration,
            location["price_per_hour"],
            total_price,
        ),
    )
    log_operation("book_slot", f"Booked {location['name']} slot {slot_number} for {vehicle_number}. Receipt {booking_id}")
    return jsonify({"success": True, "booking": get_booking(booking_id)})


def get_booking(booking_id):
    return serialize_booking(execute(
        """
        SELECT b.*, l.name AS location_name, l.address AS location_address, l.city, u.name AS user_name, u.email AS user_email
        FROM bookings b
        JOIN parking_locations l ON l.id=b.location_id
        JOIN users u ON u.id=b.user_id
        WHERE b.id=%s
        """,
        (booking_id,),
        fetchone=True,
    ))


@app.route("/api/bookings")
def get_bookings():
    if not login_required():
        return jsonify({"error": "Login required"}), 401
    status = request.args.get("status")
    params = []
    where = []
    if not admin_required():
        where.append("b.user_id=%s")
        params.append(session["user_id"])
    if status:
        where.append("b.status=%s")
        params.append(status)
    where_sql = f"WHERE {' AND '.join(where)}" if where else ""
    rows = execute(
        f"""
        SELECT b.*, l.name AS location_name, l.address AS location_address, l.city, u.name AS user_name, u.email AS user_email
        FROM bookings b
        JOIN parking_locations l ON l.id=b.location_id
        JOIN users u ON u.id=b.user_id
        {where_sql}
        ORDER BY b.created_at DESC
        """,
        tuple(params),
        fetchall=True,
    )
    return jsonify([serialize_booking(row) for row in rows])


@app.route("/api/bookings/<booking_id>", methods=["DELETE"])
def cancel_booking(booking_id):
    if not login_required():
        return jsonify({"error": "Login required"}), 401
    booking = get_booking(booking_id)
    if not booking or (not admin_required() and booking["user_id"] != session["user_id"]):
        return jsonify({"error": "Booking not found"}), 404
    execute("UPDATE bookings SET status='cancelled' WHERE id=%s", (booking_id,))
    log_operation("cancel_booking", f"Cancelled booking {booking_id}")
    return jsonify({"success": True, "booking": get_booking(booking_id)})


@app.route("/api/stats")
def get_stats():
    city = request.args.get("city", "Hubli")
    stats = execute(
        """
        SELECT COUNT(l.id) AS total_locations,
               COALESCE(SUM(l.total_slots), 0) AS total_slots,
               COALESCE(SUM(active_counts.booked), 0) AS occupied_slots
        FROM parking_locations l
        LEFT JOIN (
            SELECT location_id, COUNT(*) AS booked
            FROM bookings
            WHERE status='active'
            GROUP BY location_id
        ) active_counts ON active_counts.location_id = l.id
        WHERE l.city=%s
        """,
        (city,),
        fetchone=True,
    )
    total_slots = int(stats["total_slots"] or 0)
    occupied = int(stats["occupied_slots"] or 0)
    return jsonify(
        {
            "city": city,
            "total_locations": int(stats["total_locations"] or 0),
            "total_slots": total_slots,
            "available_slots": max(0, total_slots - occupied),
            "occupied_slots": occupied,
        }
    )


@app.route("/api/admin/summary")
def admin_summary():
    if not admin_required():
        return jsonify({"error": "Admin required"}), 401
    return jsonify(
        {
            "users": [serialize_user(row) for row in execute("SELECT * FROM users WHERE role='user' ORDER BY created_at DESC", fetchall=True)],
            "bookings": [serialize_booking(row) for row in execute(
                """
                SELECT b.*, l.name AS location_name, u.name AS user_name, u.email AS user_email
                FROM bookings b
                JOIN parking_locations l ON l.id=b.location_id
                JOIN users u ON u.id=b.user_id
                ORDER BY b.created_at DESC
                """,
                fetchall=True,
            )],
            "operations": [serialize_operation(row) for row in execute(
                """
                SELECT o.*, u.name AS user_name, u.email AS user_email
                FROM user_operations o
                LEFT JOIN users u ON u.id=o.user_id
                ORDER BY o.created_at DESC
                LIMIT 100
                """,
                fetchall=True,
            )],
        }
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
