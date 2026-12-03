from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "hostel.db"
app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_code TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            gender TEXT NOT NULL,
            course TEXT NOT NULL,
            year INTEGER NOT NULL,
            phone TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            guardian_name TEXT,
            guardian_phone TEXT,
            address TEXT,
            admission_date TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT UNIQUE NOT NULL,
            room_type TEXT NOT NULL,
            capacity INTEGER NOT NULL CHECK(capacity > 0),
            monthly_fee REAL NOT NULL CHECK(monthly_fee >= 0),
            floor INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Available'
        );
        CREATE TABLE IF NOT EXISTS allocations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            room_id INTEGER NOT NULL REFERENCES rooms(id),
            check_in TEXT NOT NULL,
            check_out TEXT,
            status TEXT NOT NULL DEFAULT 'Active'
        );
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            amount REAL NOT NULL,
            payment_date TEXT NOT NULL,
            payment_month TEXT NOT NULL,
            method TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Paid',
            reference TEXT
        );
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            complaint_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            priority TEXT NOT NULL DEFAULT 'Normal'
        );
        CREATE TABLE IF NOT EXISTS visitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            visitor_name TEXT NOT NULL,
            relationship TEXT,
            visit_date TEXT NOT NULL,
            in_time TEXT,
            out_time TEXT,
            purpose TEXT
        );
        """)
        db.commit()

def dashboard_data(db):
    total_students = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    total_rooms = db.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
    occupied = db.execute("SELECT COUNT(DISTINCT room_id) FROM allocations WHERE status='Active'").fetchone()[0]
    active_allocations = db.execute("SELECT COUNT(*) FROM allocations WHERE status='Active'").fetchone()[0]
    paid = db.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='Paid'").fetchone()[0]
    pending = db.execute("SELECT COUNT(*) FROM payments WHERE status='Pending'").fetchone()[0]
    complaints = db.execute("SELECT COUNT(*) FROM complaints WHERE status!='Resolved'").fetchone()[0]
    return dict(total_students=total_students, total_rooms=total_rooms, occupied_rooms=occupied,
                active_allocations=active_allocations, revenue=paid, pending_payments=pending,
                open_complaints=complaints, occupancy=round(occupied / total_rooms * 100) if total_rooms else 0)

@app.route("/")
def dashboard():
    with get_db() as db:
        stats = dashboard_data(db)
        recent = db.execute("""SELECT p.payment_date, p.amount, p.status, s.full_name
                               FROM payments p JOIN students s ON s.id=p.student_id
                               ORDER BY p.id DESC LIMIT 6""").fetchall()
        complaints = db.execute("""SELECT c.category,c.status,c.priority,s.full_name
                                   FROM complaints c JOIN students s ON s.id=c.student_id
                                   ORDER BY c.id DESC LIMIT 5""").fetchall()
    return render_template("dashboard.html", stats=stats, recent=recent, complaints=complaints)

@app.route("/students")
def students():
    q = request.args.get("q", "").strip()
    with get_db() as db:
        rows = db.execute("""SELECT s.*, r.room_number
            FROM students s
            LEFT JOIN allocations a ON a.student_id=s.id AND a.status='Active'
            LEFT JOIN rooms r ON r.id=a.room_id
            WHERE s.full_name LIKE ? OR s.student_code LIKE ? OR s.course LIKE ?
            ORDER BY s.id DESC LIMIT 500""", (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
    return render_template("students.html", students=rows, q=q)

@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data = [request.form.get(k, "").strip() for k in
                ["student_code","full_name","gender","course","year","phone","email","guardian_name","guardian_phone","address","admission_date"]]
        try:
            with get_db() as db:
                db.execute("""INSERT INTO students
                (student_code,full_name,gender,course,year,phone,email,guardian_name,guardian_phone,address,admission_date)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)""", data)
            flash("Student added successfully.", "success")
            return redirect(url_for("students"))
        except sqlite3.IntegrityError as e:
            flash("Could not add student. Student code or email may already exist. " + str(e), "danger")
    return render_template("student_form.html", student=None)

@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    with get_db() as db:
        student = db.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        if not student:
            flash("Student not found.", "danger")
            return redirect(url_for("students"))
        if request.method == "POST":
            keys = ["student_code","full_name","gender","course","year","phone","email","guardian_name","guardian_phone","address","admission_date"]
            vals = [request.form.get(k, "").strip() for k in keys]
            try:
                db.execute("""UPDATE students SET student_code=?,full_name=?,gender=?,course=?,year=?,phone=?,email=?,
                    guardian_name=?,guardian_phone=?,address=?,admission_date=? WHERE id=?""", vals + [student_id])
                flash("Student details updated.", "success")
                return redirect(url_for("students"))
            except sqlite3.IntegrityError as e:
                flash("Could not update student: " + str(e), "danger")
    return render_template("student_form.html", student=student)

@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    with get_db() as db:
        db.execute("DELETE FROM students WHERE id=?", (student_id,))
    flash("Student record deleted.", "success")
    return redirect(url_for("students"))

@app.route("/rooms")
def rooms():
    with get_db() as db:
        rows = db.execute("""SELECT r.*,
            (SELECT COUNT(*) FROM allocations a WHERE a.room_id=r.id AND a.status='Active') AS occupants
            FROM rooms r ORDER BY room_number""").fetchall()
    return render_template("rooms.html", rooms=rows)

@app.route("/allocations", methods=["GET", "POST"])
def allocations():
    with get_db() as db:
        if request.method == "POST":
            student_id = request.form.get("student_id")
            room_id = request.form.get("room_id")
            room = db.execute("SELECT capacity FROM rooms WHERE id=?", (room_id,)).fetchone()
            occupied = db.execute("SELECT COUNT(*) FROM allocations WHERE room_id=? AND status='Active'", (room_id,)).fetchone()[0]
            already = db.execute("SELECT COUNT(*) FROM allocations WHERE student_id=? AND status='Active'", (student_id,)).fetchone()[0]
            if not room or occupied >= room["capacity"]:
                flash("This room is full or unavailable.", "danger")
            elif already:
                flash("This student already has an active room allocation.", "warning")
            else:
                db.execute("INSERT INTO allocations(student_id,room_id,check_in,status) VALUES(?,?,?,'Active')",
                           (student_id, room_id, request.form.get("check_in") or date.today().isoformat()))
                flash("Room allocated successfully.", "success")
            return redirect(url_for("allocations"))
        active = db.execute("""SELECT a.id,a.check_in,s.full_name,s.student_code,r.room_number
            FROM allocations a JOIN students s ON s.id=a.student_id JOIN rooms r ON r.id=a.room_id
            WHERE a.status='Active' ORDER BY a.id DESC""").fetchall()
        students_list = db.execute("SELECT id,student_code,full_name FROM students ORDER BY full_name").fetchall()
        rooms_list = db.execute("""SELECT r.id,r.room_number,r.room_type,r.capacity,
            (SELECT COUNT(*) FROM allocations a WHERE a.room_id=r.id AND a.status='Active') occupants
            FROM rooms r ORDER BY r.room_number""").fetchall()
    return render_template("allocations.html", allocations=active, students=students_list, rooms=rooms_list)

@app.route("/allocations/<int:allocation_id>/checkout", methods=["POST"])
def checkout(allocation_id):
    with get_db() as db:
        db.execute("UPDATE allocations SET status='Checked Out', check_out=? WHERE id=? AND status='Active'",
                   (date.today().isoformat(), allocation_id))
    flash("Student checked out.", "success")
    return redirect(url_for("allocations"))

@app.route("/fees", methods=["GET", "POST"])
def fees():
    with get_db() as db:
        if request.method == "POST":
            db.execute("""INSERT INTO payments(student_id,amount,payment_date,payment_month,method,status,reference)
                VALUES(?,?,?,?,?,?,?)""",
                (request.form["student_id"], request.form["amount"], request.form["payment_date"],
                 request.form["payment_month"], request.form["method"], request.form["status"], request.form.get("reference","")))
            flash("Fee record saved.", "success")
            return redirect(url_for("fees"))
        payments = db.execute("""SELECT p.*,s.full_name,s.student_code FROM payments p
            JOIN students s ON s.id=p.student_id ORDER BY p.id DESC LIMIT 300""").fetchall()
        students_list = db.execute("SELECT id,full_name,student_code FROM students ORDER BY full_name").fetchall()
        totals = db.execute("""SELECT COALESCE(SUM(CASE WHEN status='Paid' THEN amount ELSE 0 END),0) paid,
            COALESCE(SUM(CASE WHEN status='Pending' THEN amount ELSE 0 END),0) pending FROM payments""").fetchone()
    return render_template("fees.html", payments=payments, students=students_list, totals=totals)

@app.route("/complaints", methods=["GET", "POST"])
def complaints():
    with get_db() as db:
        if request.method == "POST":
            db.execute("""INSERT INTO complaints(student_id,category,description,complaint_date,status,priority)
                VALUES(?,?,?,?, 'Open', ?)""",
                (request.form["student_id"], request.form["category"], request.form["description"],
                 date.today().isoformat(), request.form["priority"]))
            flash("Complaint submitted.", "success")
            return redirect(url_for("complaints"))
        rows = db.execute("""SELECT c.*,s.full_name,s.student_code FROM complaints c
            JOIN students s ON s.id=c.student_id ORDER BY c.id DESC""").fetchall()
        students_list = db.execute("SELECT id,full_name,student_code FROM students ORDER BY full_name").fetchall()
    return render_template("complaints.html", complaints=rows, students=students_list)

@app.route("/complaints/<int:complaint_id>/status", methods=["POST"])
def complaint_status(complaint_id):
    status = request.form.get("status")
    if status in ["Open", "In Progress", "Resolved"]:
        with get_db() as db:
            db.execute("UPDATE complaints SET status=? WHERE id=?", (status, complaint_id))
    flash("Complaint status updated.", "success")
    return redirect(url_for("complaints"))

@app.route("/visitors", methods=["GET", "POST"])
def visitors():
    with get_db() as db:
        if request.method == "POST":
            db.execute("""INSERT INTO visitors(student_id,visitor_name,relationship,visit_date,in_time,out_time,purpose)
                VALUES(?,?,?,?,?,?,?)""",
                (request.form["student_id"],request.form["visitor_name"],request.form.get("relationship",""),
                 request.form["visit_date"],request.form.get("in_time",""),request.form.get("out_time",""),
                 request.form.get("purpose","")))
            flash("Visitor entry added.", "success")
            return redirect(url_for("visitors"))
        rows = db.execute("""SELECT v.*,s.full_name,s.student_code FROM visitors v
            JOIN students s ON s.id=v.student_id ORDER BY v.id DESC LIMIT 300""").fetchall()
        students_list = db.execute("SELECT id,full_name,student_code FROM students ORDER BY full_name").fetchall()
    return render_template("visitors.html", visitors=rows, students=students_list)

@app.route("/reports")
def reports():
    with get_db() as db:
        course = db.execute("SELECT course,COUNT(*) total FROM students GROUP BY course ORDER BY total DESC").fetchall()
        room_report = db.execute("""SELECT r.room_number,r.capacity,
            COUNT(a.id) occupants, r.capacity-COUNT(a.id) available
            FROM rooms r LEFT JOIN allocations a ON a.room_id=r.id AND a.status='Active'
            GROUP BY r.id ORDER BY r.room_number""").fetchall()
        pending = db.execute("""SELECT s.student_code,s.full_name, SUM(p.amount) due
            FROM payments p JOIN students s ON s.id=p.student_id WHERE p.status='Pending'
            GROUP BY s.id ORDER BY due DESC""").fetchall()
        stats = dashboard_data(db)
    return render_template("reports.html", courses=course, room_report=room_report, pending=pending, stats=stats)

@app.route("/api/summary")
def api_summary():
    with get_db() as db:
        return jsonify(dashboard_data(db))

@app.route("/sql-guide")
def sql_guide():
    return render_template("sql_guide.html")

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
