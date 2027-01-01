import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import mysql.connector
from mysql.connector import Error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-local-development-key")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 2 * MAX_FILE_SIZE + 1024 * 1024

# Update these values to match your MySQL installation.
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": os.environ.get("MYSQL_PASSWORD", ""),
    "database": "student_registration"
}

COLLEGES = [
    "Anna University", "Bharathiar University", "Bharathidasan University",
    "University of Madras", "Periyar University", "Alagappa University",
    "Tamil Nadu Agricultural University", "K S Rangasamy College of Technology",
    "Kongu Engineering College", "PSG College of Technology",
    "Coimbatore Institute of Technology", "Sri Krishna College of Engineering and Technology",
    "Kumaraguru College of Technology", "Rathinam Technical Campus",
    "SRM Institute of Science and Technology", "Sathyabama Institute of Science and Technology",
    "VIT", "Saveetha Engineering College", "Panimalar Engineering College",
    "Bangalore University", "Visvesvaraya Technological University",
    "Christ University", "PES University", "RV College of Engineering",
    "BMS College of Engineering", "MS Ramaiah Institute of Technology",
    "Dayananda Sagar College of Engineering", "Jain University",
    "Other"
]

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def save_upload(file_storage, label):
    if not file_storage or not file_storage.filename:
        raise ValueError(f"Please upload the {label} marksheet.")
    if not allowed_file(file_storage.filename):
        raise ValueError(f"{label} marksheet must be PDF, JPG, JPEG or PNG.")
    file_storage.stream.seek(0, os.SEEK_END)
    size = file_storage.stream.tell()
    file_storage.stream.seek(0)
    if size > MAX_FILE_SIZE:
        raise ValueError(f"{label} marksheet exceeds the 10 KB limit.")
    if size == 0:
        raise ValueError(f"{label} marksheet is empty.")
    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    stored_name = f"{uuid.uuid4().hex}_{label.lower()}." + ext
    file_storage.save(os.path.join(UPLOAD_FOLDER, stored_name))
    return stored_name

@app.route("/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        saved_files = []
        try:
            name = request.form.get("full_name", "").strip()
            dob = request.form.get("dob", "").strip()
            gender = request.form.get("gender", "").strip()
            email = request.form.get("email", "").strip()
            phone = request.form.get("phone", "").strip()
            address = request.form.get("address", "").strip()
            college = request.form.get("college", "").strip()
            other_college = request.form.get("other_college", "").strip()
            course = request.form.get("course", "").strip()
            if not all([name, dob, gender, email, phone, address, college, course]):
                raise ValueError("Please complete all required fields.")
            if college == "Other":
                if not other_college:
                    raise ValueError("Please enter your college name.")
                college = other_college

            tenth_file = save_upload(request.files.get("tenth_marksheet"), "10th")
            saved_files.append(tenth_file)
            twelfth_file = save_upload(request.files.get("twelfth_marksheet"), "12th")
            saved_files.append(twelfth_file)

            conn = get_connection()
            cursor = conn.cursor()
            query = """
                INSERT INTO students
                (full_name, date_of_birth, gender, email, phone, address,
                 college_name, course, tenth_marksheet, twelfth_marksheet, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                name, dob, gender, email, phone, address, college, course,
                tenth_file, twelfth_file, datetime.now()
            ))
            conn.commit()
            cursor.close()
            conn.close()
            flash("Registration completed successfully! Your details have been saved.", "success")
            return redirect(url_for("register"))
        except (ValueError, Error) as exc:
            for filename in saved_files:
                path = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.exists(path):
                    os.remove(path)
            flash(str(exc) if isinstance(exc, ValueError) else
                  "Could not connect to MySQL. Check your database name, username and password.", "error")
            return redirect(url_for("register"))
    return render_template("register.html", colleges=COLLEGES)

@app.errorhandler(413)
def too_large(_error):
    flash("Upload rejected: the selected file is too large. Each marksheet must be 10 KB or smaller.", "error")
    return redirect(url_for("register"))

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(host="127.0.0.1", port=5000, debug=True)
