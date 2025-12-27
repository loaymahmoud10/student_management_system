from database import Database
import re

class Chatbot:
    def __init__(self, role="user"):
        self.db = Database()
        self.role = role.lower()
        self.grade_map = {"a": 4.0, "b": 3.0, "c": 2.0, "d": 1.0, "f": 0.0}

    def answer(self, question):
        question = question.lower()

        # -------- ADMIN COMMANDS (write operations) --------
        if question.startswith("add student"):
            if self.role != "admin":
                return "You are not authorized to add students."
            try:
                match = re.search(r'add student ([a-z ]+?) age (\d+)\s+grade ([a-f])', question)
                if not match:
                    return "Use format: add student [name] age [number] grade [A-F]"
                name = match.group(1).strip().title()
                age = int(match.group(2))
                grade = match.group(3).upper()
                self.db.insert_student(name, age, grade)
                return f"Student '{name}' added successfully!"
            except Exception as e:
                return f"Error adding student: {str(e)}"

        elif question.startswith("update student"):
            if self.role != "admin":
                return "You are not authorized to update students."
            try:
                match = re.search(r'update student (\d+).*name ([a-z ]+).*age (\d+).*grade ([a-f])', question)
                if not match:
                    return "Use format: update student [id] name [new name] age [number] grade [A-F]"
                student_id = int(match.group(1))
                name = match.group(2).strip().title()
                age = int(match.group(3))
                grade = match.group(4).upper()
                updated = self.db.update_student(student_id, name, age, grade)
                if updated:
                    return f"Student with ID {student_id} updated."
                else:
                    return f"No student found with ID {student_id}."
            except Exception as e:
                return f"Error updating student: {str(e)}"

        elif question.startswith("delete student"):
            if self.role != "admin":
                return "You are not authorized to delete students."
            try:
                match = re.search(r'delete student (\d+)', question)
                if not match:
                    return "Use format: delete student [id]"
                student_id = int(match.group(1))
                deleted = self.db.delete_student(student_id)
                if deleted:
                    return f"Student with ID {student_id} deleted."
                else:
                    return f"No student found with ID {student_id}."
            except Exception as e:
                return f"Error deleting student: {str(e)}"

        # -------- USER & ADMIN COMMANDS (read-only) --------
        elif "list" in question or "all students" in question or "show students" in question:
            students = self.db.fetch_all_students()
            if not students:
                return "No students found."
            return "\n".join([f"{s[0]}. {s[1]}, Age: {s[2]}, Grade: {s[3]}" for s in students])

        elif "top student" in question or "highest" in question:
            students = self.db.fetch_all_students()
            if not students:
                return "No student data available."

            valid_students = [s for s in students if str(s[3]).strip().lower() in self.grade_map]
            if not valid_students:
                return "No valid letter grades found."

            max_grade_value = max(self.grade_map[str(s[3]).strip().lower()] for s in valid_students)
            top_students = [s for s in valid_students if self.grade_map[str(s[3]).strip().lower()] == max_grade_value]

            result_lines = [f"ID: {s[0]}, Name: {s[1]}, Age: {s[2]}, Grade: {s[3]}" for s in top_students]
            return "Top student(s):\n" + "\n".join(result_lines)

        elif "find student by name" in question:
            try:
                phrase = "find student by name"
                idx = question.find(phrase)
                name = question[idx + len(phrase):].strip()
                if not name:
                    return "Please provide a valid name after 'find student by name'."
                results = self.db.fetch_student_by_name(name)
                if results:
                    return "\n".join([f"ID: {s[0]}, Name: {s[1]}, Age: {s[2]}, Grade: {s[3]}" for s in results])
                else:
                    return f"No student found with the name '{name}'."
            except Exception as e:
                return f"Error searching for student by name: {str(e)}"

        elif "find" in question and "id" in question:
            try:
                words = question.split()
                for i, word in enumerate(words):
                    if word == "id" and i + 1 < len(words):
                        student_id = int(words[i + 1])
                        result = self.db.fetch_student_by_id(student_id)
                        if result:
                            return f"ID: {result[0]}, Name: {result[1]}, Age: {result[2]}, Grade: {result[3]}"
                        else:
                            return f"No student found with ID {student_id}."
                return "Please provide a valid student ID after 'find student by id'."
            except Exception:
                return "Invalid input. Try: find student by id 3"

        elif "find" in question and "grade" in question:
            try:
                parts = question.split("grade")
                if len(parts) < 2:
                    return "Please specify the grade to find students by."
                grade_letter = parts[1].strip().upper()
                if grade_letter not in self.grade_map:
                    return f"Grade '{grade_letter}' is not valid. Please specify one of A, B, C, D, F."

                students = self.db.fetch_all_students()
                filtered = [s for s in students if str(s[3]).strip().upper() == grade_letter]
                if not filtered:
                    return f"No students found with grade {grade_letter}."
                return "\n".join([f"{s[0]}. {s[1]}, Age: {s[2]}, Grade: {s[3]}" for s in filtered])
            except Exception:
                return "Error processing your request for finding students by grade."

        elif ("find" in question and "age" in question) or ("students" in question and "age" in question):
            try:
                match = re.search(r'age[s]? (?:between )?(\d+)\s*(?:to|and|-)\s*(\d+)', question)
                if not match:
                    return "Please specify the age range in the format: 'find students age 10 to 15'."
                min_age = int(match.group(1))
                max_age = int(match.group(2))
                if min_age > max_age:
                    min_age, max_age = max_age, min_age

                results = self.db.fetch_students_by_age_range(min_age, max_age)
                if not results:
                    return f"No students found between ages {min_age} and {max_age}."
                return "\n".join([f"ID: {s[0]}, Name: {s[1]}, Age: {s[2]}, Grade: {s[3]}" for s in results])
            except Exception as e:
                return f"Error finding students by age range: {str(e)}"

        elif "how many" in question or "count students" in question:
            students = self.db.fetch_all_students()
            return f"There are {len(students)} students in the system."

        elif "average" in question or "mean grade" in question or "class average" in question:
            students = self.db.fetch_all_students()
            grades = [self.grade_map[str(s[3]).strip().lower()] for s in students if str(s[3]).strip().lower() in self.grade_map]

            if not grades:
                return "No valid letter grades found to compute average."
            
            avg = sum(grades) / len(grades)
            return f"The average grade is {round(avg, 2)} (on a 4.0 scale)"

        elif "help" in question:
            return (
                "Here are some things you can ask:\n"
                "- list all students\n"
                "- top student\n"
                "- find student by name [name]\n"
                "- find student by id [id]\n"
                "- find students with grade [A-F]\n"
                "- find students age [min] to [max]\n"
                "- count students\n"
                "- average grade\n"
                + ("\n--- Admin Commands ---\n"
                   "- add student [name] age [number] grade [A-F]\n"
                   "- update student [id] name [new name] age [number] grade [A-F]\n"
                   "- delete student [id]" if self.role == "admin" else "")
            )

        else:
            return "Sorry, I don't understand the question. Type 'help' to see supported queries."
