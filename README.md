# Student Registration System

A local full-stack student registration application:
- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- Database: MySQL
- MySQL Workbench is used to run and inspect the SQL database.

## 1. Requirements
- Python 3.10+
- MySQL Server running locally
- MySQL Workbench
- Your MySQL username and password

MySQL Workbench is a database GUI; the MySQL Server service must also be installed and running.

## 2. Create the database
1. Open MySQL Workbench and connect to your local MySQL instance.
2. Open `database.sql`.
3. Click the lightning bolt (Execute).
4. Confirm that the `student_registration` schema and `students` table exist.

## 3. Configure the database password
Open `app.py` and update this section:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
    "database": "student_registration"
}
```

Replace `YOUR_MYSQL_PASSWORD` with your actual MySQL password. Do not share this password or commit it to GitHub.

## 4. Install and run (Windows PowerShell)
Open PowerShell in this project folder:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py app.py
```

If PowerShell blocks activation, run this once for the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Open this address in your browser:
`http://127.0.0.1:5000`

## 5. View registrations in MySQL Workbench
Run:
```sql
USE student_registration;
SELECT * FROM students ORDER BY created_at DESC;
```

Uploaded marksheet files are saved in the local `uploads` folder. MySQL stores their filenames/paths alongside the student record. The files themselves are not stored as BLOBs in the database.

## Upload validation
Allowed formats: PDF, JPG, JPEG, PNG.
Maximum size: 10 KB for each marksheet, enforced in both browser JavaScript and the Flask backend. Browser validation is for convenience; server validation is authoritative.

**Note:** 10 KB is a very restrictive limit for real marksheets. If you intended 10 MB, change `MAX_FILE_SIZE = 10 * 1024` in `app.py` and `10 * 1024` in `static/app.js` to `10 * 1024 * 1024`, and update the displayed limit in `templates/register.html`.

## Important before real-world deployment
This starter is intended for local development. Before collecting real student data, add authentication/admin access, CSRF protection, HTTPS, stronger file-content validation and malware scanning, backups, privacy/retention rules, and secure secret management. Do not expose the Flask development server to the public internet.
