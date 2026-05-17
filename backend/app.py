# `app.py` — Village Workforce Connect Backend

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ==========================================
# FILE PATHS
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

USERS_FILE = os.path.join(BASE_DIR, "users.json")
JOBS_FILE = os.path.join(BASE_DIR, "jobs.json")
APPLICATIONS_FILE = os.path.join(BASE_DIR, "applications.json")
EARNINGS_FILE = os.path.join(BASE_DIR, "earnings.json")
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")


# ==========================================
# UTILITY FUNCTIONS
# ==========================================
def ensure_file(file_path):
    if not os.path.exists(file_path):
        with open(file_path, "w") as file:
            json.dump([], file)


def read_json(file_path):
    ensure_file(file_path)

    try:
        with open(file_path, "r") as file:
            return json.load(file)
    except Exception:
        return []



def write_json(file_path, data):
    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)



def generate_id(prefix, items):
    return f"{prefix}{len(items) + 1:03d}"


# ==========================================
# HOME
# ==========================================
@app.route("/")
def home():
    return jsonify({
        "success": True,
        "message": "Village Workforce Connect Backend Running Successfully"
    })


# ==========================================
# REGISTER
# ==========================================
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    users = read_json(USERS_FILE)

    # Check if phone already exists
    for user in users:
        if user.get("phone") == data.get("phone"):
            return jsonify({
                "success": False,
                "message": "Phone already registered"
            }), 400

    user_id = generate_id("USR", users)

    new_user = {
        "id": user_id,
        "name": data.get("name"),
        "phone": data.get("phone"),
        "village": data.get("village"),
        "role": data.get("role"),
        "password": data.get("password")
    }

    users.append(new_user)
    write_json(USERS_FILE, users)

    return jsonify({
        "success": True,
        "message": "Registration Successful",
        "user_id": user_id
    })


# ==========================================
# LOGIN
# ==========================================
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    users = read_json(USERS_FILE)

    for user in users:
        if (
            user.get("id") == data.get("user_id")
            and user.get("password") == data.get("password")
        ):
            return jsonify({
                "success": True,
                "message": "Login Successful",
                "user": user
            })

    return jsonify({
        "success": False,
        "message": "Invalid User ID or Password"
    }), 401


# ==========================================
# GET ALL JOBS
# ==========================================
@app.route("/jobs", methods=["GET"])
def get_jobs():
    jobs = read_json(JOBS_FILE)
    return jsonify(jobs)


# ==========================================
# POST NEW JOB
# ==========================================
@app.route("/jobs", methods=["POST"])
def create_job():
    data = request.get_json()

    jobs = read_json(JOBS_FILE)

    job_id = generate_id("JOB", jobs)

    new_job = {
        "job_id": job_id,
        "employer_id": data.get("employer_id"),
        "employer_name": data.get("employer_name"),
        "jobTitle": data.get("jobTitle"),
        "category": data.get("category"),
        "village": data.get("village"),
        "workersNeeded": int(data.get("workersNeeded", 1)),
        "wage": data.get("wage"),
        "duration": data.get("duration"),
        "startDate": data.get("startDate"),
        "contact": data.get("contact"),
        "skills": data.get("skills"),
        "description": data.get("description"),
        "progress": 0,
        "status": "Open",
        "selected_workers": [],
        "postedAt": datetime.now().isoformat()
    }

    jobs.append(new_job)
    write_json(JOBS_FILE, jobs)

    return jsonify({
        "success": True,
        "message": "Job posted successfully",
        "job": new_job
    })


# ==========================================
# GET JOB BY ID
# ==========================================
@app.route("/jobs/<job_id>", methods=["GET"])
def get_job(job_id):
    jobs = read_json(JOBS_FILE)

    for job in jobs:
        if job.get("job_id") == job_id:
            return jsonify(job)

    return jsonify({
        "success": False,
        "message": "Job not found"
    }), 404


# ==========================================
# APPLY FOR A JOB
# ==========================================
@app.route("/applications", methods=["POST"])
def apply_for_job():
    data = request.get_json()

    applications = read_json(APPLICATIONS_FILE)

    # Prevent duplicate application
    for application in applications:
        if (
            application.get("job_id") == data.get("job_id")
            and application.get("worker_id") == data.get("worker_id")
        ):
            return jsonify({
                "success": False,
                "message": "You have already applied for this job"
            }), 400

    application_id = generate_id("APP", applications)

    new_application = {
        "application_id": application_id,
        "job_id": data.get("job_id"),
        "worker_id": data.get("worker_id"),
        "worker_name": data.get("worker_name"),
        "phone": data.get("phone"),
        "village": data.get("village"),
        "skills": data.get("skills", ""),
        "experience": data.get("experience", ""),
        "status": "Pending",
        "appliedAt": datetime.now().isoformat()
    }

    applications.append(new_application)
    write_json(APPLICATIONS_FILE, applications)

    return jsonify({
        "success": True,
        "message": "Application submitted successfully",
        "application": new_application
    })


# ==========================================
# GET APPLICATIONS
# Optional query: ?job_id=JOB001
# ==========================================
@app.route("/applications", methods=["GET"])
def get_applications():
    applications = read_json(APPLICATIONS_FILE)

    job_id = request.args.get("job_id")

    if job_id:
        applications = [
            application
            for application in applications
            if application.get("job_id") == job_id
        ]

    return jsonify(applications)


# ==========================================
# UPDATE APPLICATION STATUS
# Selected / Rejected
# ==========================================
@app.route("/applications/<application_id>", methods=["PUT"])
def update_application(application_id):
    data = request.get_json()
    new_status = data.get("status")

    applications = read_json(APPLICATIONS_FILE)
    jobs = read_json(JOBS_FILE)

    updated_application = None

    for application in applications:
        if application.get("application_id") == application_id:
            application["status"] = new_status
            updated_application = application
            break

    if not updated_application:
        return jsonify({
            "success": False,
            "message": "Application not found"
        }), 404

    # If selected, add worker to job
    if new_status == "Selected": 
        for job in jobs:
            if job.get("job_id") == updated_application.get("job_id"):
                if "selected_workers" not in job:
                    job["selected_workers"] = []

                already_selected = any(
                    worker.get("worker_id") == updated_application.get("worker_id")
                    for worker in job["selected_workers"]
                )

                if not already_selected:
                    job["selected_workers"].append({
                        "worker_id": updated_application.get("worker_id"),
                        "worker_name": updated_application.get("worker_name")
                    })
                break

    write_json(APPLICATIONS_FILE, applications)
    write_json(JOBS_FILE, jobs)

    return jsonify({
        "success": True,
        "message": f"Application marked as {new_status}", 
        "application": updated_application
    })


# ==========================================
# UPDATE JOB PROGRESS
# ==========================================
@app.route("/jobs/<job_id>/progress", methods=["PUT"])
def update_job_progress(job_id):
    data = request.get_json()
    progress = int(data.get("progress", 0))

    jobs = read_json(JOBS_FILE)

    for job in jobs:
        if job.get("job_id") == job_id:
            job["progress"] = progress

            if progress == 0:
                job["status"] = "Not Started"
            elif progress < 100:
                job["status"] = "In Progress"
            else:
                job["status"] = "Completed"

            write_json(JOBS_FILE, jobs)

            return jsonify({
                "success": True,
                "message": "Progress updated successfully",
                "job": job
            })

    return jsonify({
        "success": False,
        "message": "Job not found"
    }), 404


# ==========================================
# MARK JOB AS COMPLETED
# ==========================================
@app.route("/jobs/<job_id>/complete", methods=["PUT"])
def complete_job(job_id):
    jobs = read_json(JOBS_FILE)
    earnings = read_json(EARNINGS_FILE)
    history = read_json(HISTORY_FILE)

    for job in jobs:
        if job.get("job_id") == job_id:
            job["progress"] = 100
            job["status"] = "Completed"

            wage = int(job.get("wage", 0))
            duration = int(job.get("duration", 1))
            total_per_worker = wage * duration

            for worker in job.get("selected_workers", []):
                earning_id = generate_id("ERN", earnings)
                history_id = generate_id("HIS", history)

                earning_record = {
                    "earning_id": earning_id,
                    "worker_id": worker.get("worker_id"),
                    "job_id": job.get("job_id"),
                    "title": job.get("jobTitle"),
                    "employer": job.get("employer_name"),
                    "village": job.get("village"),
                    "amount": total_per_worker,
                    "date": datetime.now().strftime("%Y-%m-%d")
                }

                history_record = {
                    "history_id": history_id,
                    "worker_id": worker.get("worker_id"),
                    "job_id": job.get("job_id"),
                    "title": job.get("jobTitle"),
                    "employer": job.get("employer_name"),
                    "village": job.get("village"),
                    "earnings": total_per_worker,
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "status": "Completed"
                }

                earnings.append(earning_record)
                history.append(history_record)

            write_json(JOBS_FILE, jobs)
            write_json(EARNINGS_FILE, earnings)
            write_json(HISTORY_FILE, history)

            return jsonify({
                "success": True,
                "message": "Job marked as completed",
                "job": job
            })

    return jsonify({
        "success": False,
        "message": "Job not found"
    }), 404


# ==========================================
# GET EARNINGS FOR WORKER
# ==========================================
@app.route("/earnings/<worker_id>", methods=["GET"])
def get_earnings(worker_id):
    earnings = read_json(EARNINGS_FILE)

    worker_earnings = [
        record
        for record in earnings
        if record.get("worker_id") == worker_id
    ]

    return jsonify(worker_earnings)


# ==========================================
# GET WORK HISTORY FOR WORKER
# ==========================================
@app.route("/history/<worker_id>", methods=["GET"])
def get_history(worker_id):
    history = read_json(HISTORY_FILE)

    worker_history = [
        record
        for record in history
        if record.get("worker_id") == worker_id
    ]

    return jsonify(worker_history)


# ==========================================
# RUN SERVER
# ==========================================
if __name__ == "__main__":
    # Ensure all data files exist
    for file_path in [
        USERS_FILE,
        JOBS_FILE,
        APPLICATIONS_FILE,
        EARNINGS_FILE,
        HISTORY_FILE
    ]:
        ensure_file(file_path)

    app.run(debug=True)

