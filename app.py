import streamlit as st
import json
import bcrypt
from chatbot import Chatbot
from database import Database

# Load users from users.json
def load_users():
    with open("users.json", "r") as f:
        return json.load(f)["users"]

# Save a new user with hashed password
def save_user(username, password):
    users = load_users()
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    users.append({"username": username, "password": hashed})
    with open("users.json", "w") as f:
        json.dump({"users": users}, f, indent=4)

# Validate admin credentials and return detailed status
def check_admin_credentials(username, password):
    with open("credentials.json", "r") as f:
        admin = json.load(f)["admin"]
        if username != admin["username"]:
            return "invalid_username"
        if not bcrypt.checkpw(password.encode("utf-8"), admin["password"].encode("utf-8")):
            return "invalid_password"
        return "success"

# Validate user credentials and return detailed status
def check_user_credentials(username, password):
    users = load_users()
    for user in users:
        if user["username"] == username:
            if bcrypt.checkpw(password.encode(), user["password"].encode()):
                return "success"
            else:
                return "invalid_password"
    return "invalid_username"

# Admin Dashboard
def admin_dashboard():
    st.header("Admin Dashboard")
    db = Database()
    chatbot = Chatbot(role="admin")

    menu = st.radio("Choose operation", ["Add Student", "View Students", "Update Student", "Delete Student", "Chatbot"])

    if menu == "Add Student":
        st.subheader("Add Student")
        name = st.text_input("Name", key="add_name")
        age = st.number_input("Age", min_value=5, key="add_age")
        grade = st.selectbox("Grade", ["A", "B", "C", "D", "F"], key="add_grade")
        if st.button("Add", key="add_button"):
            db.insert_student(name, age, grade)
            st.success(f"Student '{name}' added!")

    elif menu == "View Students":
        st.subheader("All Students")
        students = db.fetch_all_students()
        for s in students:
            st.write(f"{s[0]}. {s[1]} - Age: {s[2]}, Grade: {s[3]}")

    elif menu == "Update Student":
        st.subheader("Update Student Info")
        students = db.fetch_all_students()
        if students:
            st.write("### Current Students:")
            st.table([{"ID": s[0], "Name": s[1], "Age": s[2], "Grade": s[3]} for s in students])
        else:
            st.info("No students in the database.")

        student_id = st.number_input("Student ID", min_value=1, key="update_id")
        name = st.text_input("New Name", key="update_name")
        age = st.number_input("Age", min_value=5, key="update_age")
        grade = st.selectbox("Grade", ["A", "B", "C", "D", "F"], key="update_grade")
        if st.button("Update", key="update_button"):
            updated = db.update_student(student_id, name, age, grade)
            if updated == 0:
                st.warning(f"No student found with ID {student_id}.")
            else:
                st.success("Student updated successfully!")

    elif menu == "Delete Student":
        st.subheader("Delete Student")
        students = db.fetch_all_students()
        if students:
            st.write("### Current Students:")
            st.table([{"ID": s[0], "Name": s[1], "Age": s[2], "Grade": s[3]} for s in students])
        else:
            st.info("No students in the database.")

        student_id = st.number_input("Student ID to delete", min_value=1, key="delete_id")
        if st.button("Delete", key="delete_button"):
            deleted = db.delete_student(student_id)
            if deleted == 0:
                st.warning(f"No student found with ID {student_id}.")
            else:
                st.success(f"Student with ID {student_id} deleted.")

    elif menu == "Chatbot":
        st.subheader("Admin Chatbot")
        question = st.text_input("Ask something related to students:")
        if st.button("Ask", key="admin_ask"):
            response = chatbot.answer(question)
            st.text_area("Response", response, height=200)

# User Chatbot Interface
def user_dashboard():
    st.header("User Chatbot")
    chatbot = Chatbot(role="user")
    question = st.text_input("Ask the chatbot about student data:")
    if st.button("Ask", key="user_ask"):
        response = chatbot.answer(question)
        st.text_area("Response", response, height=200)

# ---------------- Main App ----------------
st.title("Student Database Management System")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_type" not in st.session_state:
    st.session_state.user_type = None

if st.session_state.logged_in:
    if st.session_state.user_type == "admin":
        admin_dashboard()
    elif st.session_state.user_type == "user":
        user_dashboard()
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_type = None
        st.rerun()
else:
    page = st.sidebar.selectbox("Select Page", ["Login", "Register"])

    if page == "Register":
        st.subheader("Register New User")
        username = st.text_input("Username (case-sensitive)", key="reg_user")
        password = st.text_input("Password", type="password", key="reg_pass")
        if st.button("Register"):
            save_user(username, password)
            st.success("User registered! You can now log in.")

    elif page == "Login":
        st.subheader("Login")
        username = st.text_input("Username (case-sensitive)", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            admin_status = check_admin_credentials(username, password)
            user_status = check_user_credentials(username, password)

            if admin_status == "success":
                st.session_state.logged_in = True
                st.session_state.user_type = "admin"
                st.success("Welcome Admin!")
                st.rerun()
            elif user_status == "success":
                st.session_state.logged_in = True
                st.session_state.user_type = "user"
                st.success(f"Welcome {username}!")
                st.rerun()
            elif admin_status == "invalid_username" and user_status == "invalid_username":
                st.error("Invalid username.")
            else:
                st.error("Invalid password.")
