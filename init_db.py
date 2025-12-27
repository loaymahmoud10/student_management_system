import sqlite3

# Create new database file
conn = sqlite3.connect("student_db.sqlite")
cursor = conn.cursor()

# Safely create the students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    grade TEXT
)
""")

conn.commit()
conn.close()
print("student_db.sqlite has been created successfully.")
