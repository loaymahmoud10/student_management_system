## Student Management System

A simple Student Management System built using Streamlit and SQLite.
The application provides an Admin Dashboard for managing student records and a User Chatbot interface for basic student-related queries.

## Features

## Admin Dashboard

Add new students (name, age, grade)

View all student records in a table

Update existing student information

Delete student records

Persistent data storage using SQLite

## User Chatbot

Interactive chatbot interface

Responds to basic educational and student-related questions

## Tech Stack

Frontend: Streamlit
Backend: Python
Database: SQLite

## Project Structure
student_management_system/
├── app.py              # Main Streamlit application
├── init_db.py          # Database initialization script
├── Database.py         # Database operations (CRUD)
├── requirements.txt    # Python dependencies
└── student_db.sqlite   # SQLite database (auto-created)

## Installation

Clone the repository

git clone https://github.com/loaymahmoud10/student_management_system.git
cd student_management_system


Create a virtual environment (recommended)

python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows


Install dependencies

pip install -r requirements.txt

Database Setup

Initialize the database before running the app:

python init_db.py


This will create the student_db.sqlite file automatically.

Running the Application

Start the Streamlit app using:

streamlit run app.py


The app will open in your browser at:

http://localhost:8501

## Notes

The SQLite database file (student_db.sqlite) is generated locally and should not be committed to GitHub.

This project is intended for educational purposes and can be extended with authentication, advanced chatbot logic, or cloud databases.

## Future Improvements

Admin authentication
Advanced chatbot (NLP-based)
Export student records
Role-based access control