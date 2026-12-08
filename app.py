from flask import Flask, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = "meditrack-change-this-secret"

DATABASE = "meditrack.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database tables
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            name TEXT NOT NULL,
            specialization TEXT,
            experience INTEGER DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            appointment_date TEXT,
            appointment_time TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)

    conn.commit()
    conn.close()


# Login protection
def login_required(role=None):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):

            if "user_id" not in session:
                return redirect(url_for("login"))

            if role and session.get("role") != role:
                return "Access denied", 403

            return function(*args, **kwargs)

        return wrapper
    return decorator


# Home page
@app.route("/")
def home():
    return render_template("home.html")


# Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        role = request.form["role"]

        if not name or not email or len(password) < 8:
            return "Enter valid details. Password must be at least 8 characters.", 400

        if role not in ["patient", "doctor"]:
            return "Invalid role", 400

        conn = get_db()

        try:
            cursor = conn.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, ?)
            """, (
                name,
                email,
                generate_password_hash(password),
                role
            ))

            user_id = cursor.lastrowid

            if role == "doctor":
                conn.execute("""
                    INSERT INTO doctors
                    (user_id, name, specialization, experience)
                    VALUES (?, ?, ?, ?)
                """, (user_id, name, "General", 0))

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Email already registered", 400

        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db()

        user = conn.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            return redirect(url_for("dashboard"))

        return "Invalid email or password", 401

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
@login_required()
def dashboard():

    conn = get_db()

    if session["role"] == "patient":

        appointments = conn.execute("""
            SELECT a.*, d.name AS doctor_name
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            WHERE a.patient_id = ?
        """, (session["user_id"],)).fetchall()

    elif session["role"] == "doctor":

        appointments = conn.execute("""
            SELECT a.*, u.name AS patient_name
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN users u ON a.patient_id = u.id
            WHERE d.user_id = ?
        """, (session["user_id"],)).fetchall()

    else:
        conn.close()
        return "Access denied", 403

    conn.close()

    return render_template(
        "dashboard.html",
        appointments=appointments
    )
# Find doctors with search
@app.route("/doctors")
@login_required("patient")
def doctors():

    search = request.args.get("search", "").strip()

    conn = get_db()

    all_doctors = conn.execute("""
        SELECT * FROM doctors
        WHERE
            name LIKE ?
            OR specialization LIKE ?
            OR designation LIKE ?
            OR hospital LIKE ?
        ORDER BY name
    """, (
        f"%{search}%",
        f"%{search}%",
        f"%{search}%",
        f"%{search}%"
    )).fetchall()

    conn.close()

    return render_template(
        "doctors.html",
        doctors=all_doctors,
        search=search
    )


# Individual doctor profile
@app.route("/doctor/<int:doctor_id>")
@login_required("patient")
def doctor_profile(doctor_id):

    conn = get_db()

    doctor = conn.execute("""
        SELECT * FROM doctors WHERE id = ?
    """, (doctor_id,)).fetchone()

    conn.close()

    if not doctor:
        return "Doctor not found", 404

    return render_template(
        "doctor_profile.html",
        doctor=doctor
    )
 
# Accept or reject appointment
@app.route("/appointment/<int:appointment_id>/<status>", methods=["POST"])
@login_required("doctor")
def update_appointment(appointment_id, status):

    if status not in ["Accepted", "Rejected"]:
        return "Invalid status", 400

    conn = get_db()

    doctor = conn.execute("""
        SELECT id FROM doctors WHERE user_id = ?
    """, (session["user_id"],)).fetchone()

    if not doctor:
        conn.close()
        return "Doctor profile not found", 404

    result = conn.execute("""
        UPDATE appointments
        SET status = ?
        WHERE id = ? AND doctor_id = ?
    """, (status, appointment_id, doctor["id"]))

    conn.commit()
    conn.close()

    if result.rowcount == 0:
        return "Appointment not found", 404

    return redirect(url_for("dashboard"))


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)