import sqlite3

class Database:
    def __init__(self, db_name='student_db.sqlite'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()

    def insert_student(self, name, age, grade):
        # Check if the table is empty
        self.cursor.execute("SELECT COUNT(*) FROM students")
        row_count = self.cursor.fetchone()[0]

        # If empty, reset AUTOINCREMENT counter
        if row_count == 0:
            self.cursor.execute("DELETE FROM sqlite_sequence WHERE name='students'")

        # Insert the new student
        self.cursor.execute(
            "INSERT INTO students (name, age, grade) VALUES (?, ?, ?)",
            (name, age, grade)
        )
        self.conn.commit()

    def fetch_all_students(self):
        self.cursor.execute("SELECT * FROM students")
        return self.cursor.fetchall()
    
    def fetch_student_by_id(self, student_id):
        self.cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        return self.cursor.fetchone()
    
    def fetch_student_by_name(self, name):
        search_pattern = f"%{name}%"
        self.cursor.execute(
            "SELECT * FROM students WHERE name LIKE ? COLLATE NOCASE",
            (search_pattern,)
        )
        return self.cursor.fetchall()
    
    def fetch_students_by_age_range(self, min_age, max_age):
        self.cursor.execute(
            "SELECT * FROM students WHERE age BETWEEN ? AND ?",
            (min_age, max_age)
        )
        return self.cursor.fetchall()
    
    def update_student(self, student_id, name, age, grade):
        self.cursor.execute(
            "UPDATE students SET name=?, age=?, grade=? WHERE id=?",
            (name, age, grade, student_id)
        )
        self.conn.commit()
        return self.cursor.rowcount
 
    def delete_student(self, student_id):
        self.cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
        self.conn.commit()
        return self.cursor.rowcount
