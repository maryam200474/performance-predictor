import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()

# Assume student_id = 1

# MARKS
c.execute("INSERT INTO marks (student_id, subject, series1, series2, series3) VALUES (1, 'Math', 85, 90, NULL)")
c.execute("INSERT INTO marks (student_id, subject, series1, series2, series3) VALUES (1, 'Physics', 78, NULL, NULL)")

# ASSIGNMENTS
c.execute("INSERT INTO assignments (student_id, subject, assignment1, assignment2) VALUES (1, 'Math', 95, NULL)")

# ATTENDANCE
c.execute("INSERT INTO attendance (student_id, subject, january, february, march) VALUES (1, 'Math', 100, 95, NULL)")


c.execute("INSERT OR IGNORE INTO teachers (name, email, password) VALUES (?, ?, ?)",
          ("Mr. Ali", "ali@school.com", "12345"))

conn.commit()
conn.close()
print("✅ Dummy teacher added!")