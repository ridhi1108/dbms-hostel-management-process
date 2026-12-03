# Hostel Management System (Python + Flask + SQLite)

A beginner-friendly DBMS mini-project with a responsive admin dashboard, real SQL database, CRUD operations, room allocation, fee records, complaints, visitors and reports.

## Requirements
- Python 3.10 or newer
- VS Code (recommended)
- Internet connection only for the first install of Flask and Bootstrap CDN

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `hostel_management_system` folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:
   `py -m venv venv`
5. Activate it:
   PowerShell: `.\venv\Scripts\Activate.ps1`
   If PowerShell blocks activation, use Command Prompt and run: `venv\Scripts\activate.bat`
6. Install Flask:
   `py -m pip install -r requirements.txt`
7. Create the database tables and start the app:
   `py app.py`
8. Open `http://127.0.0.1:5000` in your browser.
9. Keep the terminal open while using the website. Press Ctrl+C to stop it.

## Add the 800 sample students
Stop the app with Ctrl+C, then run:
`py seed.py`
Then restart:
`py app.py`

The seed script creates 800 students, 60 rooms and related allocations, payment, complaint and visitor records. Running `seed.py` again resets and repopulates the sample data, so do not run it after entering real project data unless you want to reset the database.

## Main pages
- Dashboard: `/`
- Students: `/students`
- Rooms: `/rooms`
- Allocations: `/allocations`
- Fees: `/fees`
- Complaints: `/complaints`
- Visitors: `/visitors`
- Reports: `/reports`
- SQL guide: `/sql-guide`

## Database tables
`students`, `rooms`, `allocations`, `payments`, `complaints`, `visitors`

## Important DBMS concepts demonstrated
- Primary keys and foreign keys
- NOT NULL, UNIQUE and CHECK constraints
- One-to-many relationships
- INNER JOIN and LEFT JOIN
- GROUP BY and aggregate functions
- INSERT, SELECT, UPDATE and DELETE
- Parameterized SQL queries

## Suggested viva explanation
The frontend is built with HTML, CSS and Bootstrap. Flask handles HTTP requests and connects the forms to SQLite using Python's `sqlite3` module. SQLite stores all records in `hostel.db`. When a user adds a student, Flask executes a parameterized INSERT query. When the student list is opened, a SELECT query retrieves the records and displays them in an HTML table.

## Note
This is an educational starter project. Before public deployment, add login/authentication, role-based permissions, CSRF protection, secure secret management, validation, backups and production server configuration. Do not use real personal data in the demo database.
