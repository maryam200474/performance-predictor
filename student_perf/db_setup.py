import sqlite3

# Connect to database
conn = sqlite3.connect('database.db')
c = conn.cursor()

# ---------------- STUDENTS TABLE ----------------
c.execute('''
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reg_no TEXT UNIQUE,
    name TEXT,
    dob TEXT,
    semester INTEGER,
    email TEXT UNIQUE,
    phone TEXT,
    password TEXT
)
''')

# ---------------- PAST SEMESTER TABLE ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS past_semester (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    semester INTEGER,
    gpa REAL,
    avg_internal REAL,
    avg_attendance REAL
)
''') 


# ---------------- MARKS TABLE ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject TEXT,
    series1 INTEGER,
    series2 INTEGER,
    series3 INTEGER
)
''')

# ---------------- ASSIGNMENTS TABLE ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject TEXT,
    assignment1 INTEGER,
    assignment2 INTEGER
)
''')

# ---------------- ATTENDANCE TABLE ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject TEXT,
    january INTEGER,
    february INTEGER,
    march INTEGER
)
''')

# ---------------- TEACHERS TABLE ----------------
c.execute('''
CREATE TABLE IF NOT EXISTS teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT
)
''')



conn.commit()
conn.close()
print("✅ All tables including teachers created!")