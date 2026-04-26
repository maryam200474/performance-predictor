
from flask import Flask, request, render_template, redirect, session
import sqlite3
import joblib

app = Flask(__name__)
app.secret_key = "secret123"

DB = "database.db"
model = joblib.load("model.pkl")

otp_store = {}
import random

def generate_otp():
    return str(random.randint(100000, 999999))
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # 1. CREATE TABLES FIRST (ALWAYS FIRST)

    c.execute("""
    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)
    c.execute("""
CREATE TABLE IF NOT EXISTS past_semester (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    semester INTEGER,
    gpa REAL,
    avg_internal REAL,
    avg_attendance REAL
)
""")

    c.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT UNIQUE,
        name TEXT,
        dob TEXT,
        reg_no TEXT,
        semester INTEGER,
        email TEXT UNIQUE,
        phone TEXT,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS marks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        subject TEXT,
        series1 INTEGER,
        series2 INTEGER,
        series3 INTEGER
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        subject TEXT,
        assignment1 INTEGER,
        assignment2 INTEGER
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        subject TEXT,
        january INTEGER,
        february INTEGER,
        march INTEGER
    )
    """)
   
    # 2. INSERT DEFAULT TEACHER SAFELY (ONLY IF NOT EXISTS)

    c.execute("SELECT * FROM teachers WHERE email=?", ("admin@gmail.com",))
    exists = c.fetchone()

    if not exists:
        c.execute("""
        INSERT INTO teachers (name, email, password)
        VALUES (?, ?, ?)
        """, ("Admin", "admin@gmail.com", "1234"))

    conn.commit()
    conn.close()

init_db()
conn = sqlite3.connect(DB)
c = conn.cursor()

c.execute("SELECT * FROM teachers")
print(c.fetchall())
# 🔥 DEBUG: CHECK WHAT DATA EXISTS IN DB
conn = sqlite3.connect(DB)
c = conn.cursor()



conn.close()
conn.close()
# ---------------- SAFE ----------------
def safe(v):
    try:
        return float(v)
    except:
        return 0


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        conn = sqlite3.connect(DB)
        c = conn.cursor()

        name = request.form.get("name")
        dob = request.form.get("dob")
        reg_no = request.form.get("reg_no")
        semester = request.form.get("semester")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password = request.form.get("password")

        # ---------------- BASIC VALIDATION ----------------

        if not phone.isdigit() or len(phone) != 10:
            conn.close()
            return "⚠ Phone must be exactly 10 digits"

        if not semester.isdigit() or int(semester) < 1 or int(semester) > 8:
            conn.close()
            return "⚠ Invalid semester selected"

        # ---------------- DUPLICATE CHECK ----------------

        c.execute("SELECT * FROM students WHERE email=?", (email,))
        if c.fetchone():
            conn.close()
            return "⚠ Email already exists"

        c.execute("SELECT * FROM students WHERE phone=?", (phone,))
        if c.fetchone():
            conn.close()
            return "⚠ Phone number already exists"

        c.execute("SELECT * FROM students WHERE reg_no=?", (reg_no,))
        if c.fetchone():
            conn.close()
            return "⚠ Registration number already exists"

        # ---------------- PASSWORD VALIDATION ----------------
        import re
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{10,}$'

        if not re.match(pattern, password):
            conn.close()
            return "⚠ Weak password! Must be 10+ chars with uppercase, lowercase, number & special character"

        # ---------------- INSERT ----------------

        c.execute("""
            INSERT INTO students (student_id, name, dob, reg_no, semester, email, phone, password)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            reg_no,
            name,
            dob,
            reg_no,
            semester,
            email,
            phone,
            password
        ))

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = sqlite3.connect(DB)
        c = conn.cursor()

        c.execute("""
        SELECT * FROM students WHERE email=? AND password=?
        """, (request.form.get("email"), request.form.get("password")))

        user = c.fetchone()
        conn.close()

        if user:
            session["reg_no"] = user[4]   # ✅ FIXED
            return redirect("/dashboard")

        return "❌ Invalid login"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "reg_no" not in session:
        return redirect("/login")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    SELECT student_id, name, dob, reg_no, semester, email
    FROM students
    WHERE reg_no=?
    """, (session["reg_no"],))

    user = c.fetchone()
    conn.close()

    return render_template("dashboard.html", user=user)


@app.route("/current")
def current():
    if "reg_no" not in session:
        return redirect("/login")

    sid = session["reg_no"]

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT * FROM marks WHERE student_id=?", (sid,))
    marks = c.fetchall()

    c.execute("SELECT * FROM assignments WHERE student_id=?", (sid,))
    assignments = c.fetchall()

    c.execute("SELECT * FROM attendance WHERE student_id=?", (sid,))
    attendance = c.fetchall()

    conn.close()

    # -------- ATTENDANCE FIX --------
    attendance_rows = []
    all_vals = []

    for a in attendance:
        jan = safe(a[3])
        feb = safe(a[4])
        mar = safe(a[5])

        avg = (jan + feb + mar) / 3 if (jan or feb or mar) else 0

        attendance_rows.append({
            "subject": a[2],
            "jan": jan,
            "feb": feb,
            "mar": mar,
            "avg": round(avg, 2)
        })

        all_vals.extend([jan, feb, mar])

    attendance_avg = round(sum(all_vals) / len(all_vals), 2) if all_vals else 0

    # 🔥 IMPORTANT: SEND DIRECTLY (NOT INSIDE result)
    return render_template(
        "current_sem.html",
        marks=marks,
        assignments=assignments,
        attendance_rows=attendance_rows,
        attendance_avg=attendance_avg
    )
    # ---------------- ATTENDANCE ROWS ----------------
    attendance_rows = []
    all_vals = []

    for a in attendance:
        jan = safe(a[3])
        feb = safe(a[4])
        mar = safe(a[5])

        avg = (jan + feb + mar) / 3 if (jan or feb or mar) else 0

        attendance_rows.append({
            "subject": a[2],
            "jan": jan,
            "feb": feb,
            "mar": mar,
            "avg": round(avg, 2)
        })

        all_vals.extend([jan, feb, mar])

    attendance_avg = round(sum(all_vals) / len(all_vals), 2) if all_vals else 0

    return render_template(
        "current_sem.html",
        marks=marks,
        assignments=assignments,
        attendance_rows=attendance_rows,
        attendance_avg=attendance_avg
    )

# ---------------- PAST ----------------
@app.route("/past", methods=["GET", "POST"])
def past():
    if "reg_no" not in session:
        return redirect("/login")

    data = None
    message = None

    if request.method == "POST":
        sem = request.form.get("semester")
        reg_no = session["reg_no"]

        conn = sqlite3.connect(DB)
        c = conn.cursor()

        c.execute("""
        SELECT semester, gpa, avg_internal, avg_attendance
        FROM past_semester
        WHERE student_id=? AND semester=?
        """, (reg_no, sem))

        row = c.fetchone()
        conn.close()

        if row:
            data = {
                "semester": row[0],
                "gpa": row[1],
                "avg_internal": row[2],
                "avg_attendance": row[3]
            }
        else:
            message = "⚠ No data found for selected semester"

    return render_template("past.html", data=data, message=message)
# ----------------UPLOAD PAST ----------------

@app.route("/upload_past", methods=["GET", "POST"])
def upload_past():
    if "teacher_id" not in session:
        return redirect("/teacher_login")

    if request.method == "POST":
        conn = sqlite3.connect(DB)
        c = conn.cursor()

        c.execute("""
        INSERT INTO past_semester (student_id, semester, gpa, avg_internal, avg_attendance)
        VALUES (?, ?, ?, ?, ?)
        """, (
            request.form.get("student_id"),
            request.form.get("semester"),
            request.form.get("gpa"),
            request.form.get("avg_internal"),
            request.form.get("avg_attendance")
        ))

        conn.commit()
        conn.close()

        return "✅ Past semester uploaded successfully"

    return render_template("upload_past.html")


# ---------------- TEACHER LOGIN ----------------
@app.route("/teacher_login", methods=["GET", "POST"])
def teacher_login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        print("DEBUG:", email, password)  # 🔥 IMPORTANT CHECK

        conn = sqlite3.connect(DB)
        c = conn.cursor()

        c.execute("SELECT * FROM teachers WHERE email=?", (email,))
        teacher = c.fetchone()

        conn.close()

        print("FOUND:", teacher)  # 🔥 DEBUG

        if teacher:
            if teacher[3] == password:
                session["teacher_id"] = teacher[0]
                return redirect("/teacher")

        return "❌ Invalid teacher login"

    return render_template("teacher_login.html")


# ---------------- TEACHER ----------------
@app.route("/teacher")
def teacher():
    if "teacher_id" not in session:
        return redirect("/teacher_login")

    return render_template("teacher.html")


# ---------------- TEACHER INPUT ----------------
@app.route("/teacher_current", methods=["GET", "POST"])
def teacher_current():
    if "teacher_id" not in session:
        return redirect("/teacher_login")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # 🔥 GET ALL STUDENTS FOR DROPDOWN
    c.execute("SELECT reg_no FROM students")
    students = c.fetchall()

    if request.method == "POST":
        reg_no = request.form.get("reg_no")
        subject = request.form.get("subject")

        # MARKS
        c.execute("""
        INSERT INTO marks (student_id, subject, series1, series2, series3)
        VALUES (?, ?, ?, ?, ?)
        """, (reg_no, subject,
              request.form.get("series1"),
              request.form.get("series2"),
              request.form.get("series3")))

        # ASSIGNMENTS
        c.execute("""
        INSERT INTO assignments (student_id, subject, assignment1, assignment2)
        VALUES (?, ?, ?, ?)
        """, (reg_no, subject,
              request.form.get("assignment1"),
              request.form.get("assignment2")))

        # ATTENDANCE
        c.execute("""
        INSERT INTO attendance (student_id, subject, january, february, march)
        VALUES (?, ?, ?, ?, ?)
        """, (reg_no, subject,
              request.form.get("january"),
              request.form.get("february"),
              request.form.get("march")))

        conn.commit()
        conn.close()

        return "✅ Saved Successfully"
      
    # 🔥 THIS WAS MISSING — VERY IMPORTANT
    conn.close()
    return render_template("teacher_current.html", students=students)
@app.route("/prediction", methods=["GET", "POST"])
def prediction():
    result = None
    alert = None
    suggestion = ""

    if request.method == "POST":
        reg_no = request.form.get("reg_no")

        conn = sqlite3.connect(DB)
        c = conn.cursor()

        # ---------------- FETCH DATA ----------------
        c.execute("SELECT series1, series2, series3 FROM marks WHERE student_id=?", (reg_no,))
        marks = c.fetchall()

        c.execute("SELECT * FROM assignments WHERE student_id=?", (reg_no,))
        assignments = c.fetchall()

        c.execute("SELECT * FROM attendance WHERE student_id=?", (reg_no,))
        attendance = c.fetchall()

        conn.close()

        # ---------------- INTERNAL ----------------
        s1, s2, s3 = [], [], []

        for m in marks:
            s1.append(safe(m[0]))
            s2.append(safe(m[1]))
            s3.append(safe(m[2]))

        avg1 = sum(s1) / len(s1) if s1 else 0
        avg2 = sum(s2) / len(s2) if s2 else 0
        avg3 = sum(s3) / len(s3) if s3 else 0

        scores = [avg1, avg2, avg3]
        scores = [x for x in scores if x > 0]

        if len(scores) >= 2:
            internal_avg = sum(sorted(scores, reverse=True)[:2]) / 2
        elif len(scores) == 1:
            internal_avg = scores[0]
        else:
            internal_avg = 0

        # ---------------- ASSIGNMENT ----------------
        values = []

        for a in assignments:
            if a[3] is not None:
                values.append(safe(a[3]))
            if a[4] is not None:
                values.append(safe(a[4]))

        if len(values) == 1:
            assignment_avg = values[0]
        elif len(values) > 1:
            assignment_avg = sum(values) / len(values)
        else:
            assignment_avg = 0

        # ---------------- ATTENDANCE ----------------
        attendance_rows = []
        all_vals = []

        for a in attendance:
            jan = safe(a[3])
            feb = safe(a[4])
            mar = safe(a[5])

            subject_avg = (jan + feb + mar) / 3 if (jan or feb or mar) else 0

            attendance_rows.append({
                "subject": a[2],
                "jan": jan,
                "feb": feb,
                "mar": mar,
                "avg": round(subject_avg, 2)
            })

            all_vals.extend([jan, feb, mar])

        attendance_avg = round(sum(all_vals) / len(all_vals), 2) if all_vals else 0

        # ---------------- ML MODEL ----------------
        print("DEBUG INPUT:", internal_avg, attendance_avg, assignment_avg)
        pred = model.predict([[internal_avg, attendance_avg, assignment_avg]])[0]
        print("PREDICTION:", pred)
        # ---------------- ALERT ----------------
        if len(marks) <= 1:
            alert = "⚠ Limited academic data — prediction may not be fully accurate"

        # ---------------- HUMAN ADVICE ----------------
        strength = []
        warning = []
        message = ""

        # INTERNAL
        if internal_avg >= 32:
            strength.append("your internal marks are excellent")
        elif internal_avg >= 26:
            strength.append("your internal performance is strong")
        elif internal_avg >= 20:
            warning.append("your internal marks are just average")
        elif internal_avg >= 15:
            warning.append("your internal performance is weak and needs attention")
        else:
            warning.append("your internal performance is critically low")

        # ASSIGNMENT
        if assignment_avg >= 9:
            strength.append("your assignments are handled with great consistency")
        elif assignment_avg >= 7:
            strength.append("your assignment work is decent but can be improved")
        elif assignment_avg >= 5:
            warning.append("your assignments are being handled at an average level")
        else:
            warning.append("you are losing easy marks in assignments")

        # ATTENDANCE
        if attendance_avg >= 90:
            strength.append("your attendance shows strong discipline")
        elif attendance_avg >= 80:
            strength.append("your attendance is good but still needs consistency")
        elif attendance_avg >= 75:
            warning.append("your attendance is on the borderline")
        else:
            warning.append("your attendance is too low and risky")

        # FINAL MESSAGE
        if strength:
            message += "I can see that " + ", and ".join(strength) + ". "

        if warning:
            message += "But at the same time, " + ", and ".join(warning) + ". "

        if internal_avg >= 28 and assignment_avg >= 8 and attendance_avg >= 85:
            message += "Overall, you're performing like a strong student — just keep this rhythm."
        elif internal_avg < 20 and attendance_avg < 75:
            message += "This is a warning phase — fix your routine now."
        else:
            message += "You are close to improvement — consistency will change everything."

        suggestion = message

        # ---------------- RESULT ----------------
        result = {
            "reg_no": reg_no,
            "internal_avg": round(internal_avg, 2),
            "attendance": attendance_avg,
            "assignment": round(assignment_avg, 2),
            "attendance_rows": attendance_rows,
            "prediction": pred,
            "alert": alert,
            "suggestion": suggestion
        }

    return render_template("prediction.html", result=result)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)