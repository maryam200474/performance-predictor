import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

c.execute("SELECT * FROM past_semester")
rows = c.fetchall()

print("🔥 PAST SEMESTER DATA:")
for r in rows:
    print(r)

conn.close()