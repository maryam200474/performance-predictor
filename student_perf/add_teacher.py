import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()

c.execute("INSERT INTO teachers (name, email, password) VALUES (?, ?, ?)",
          ("Mr. Ali", "ali@school.com", "12345"))

conn.commit()
conn.close()

print("✅ Teacher added successfully!")