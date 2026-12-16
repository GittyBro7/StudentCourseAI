import os
import csv
import io
import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from core.rules import evaluate_eligibility
from core.chatbot import generate_guidance
from core.database import init_db, get_db, StudentRecord, CourseQuota
from core.ml_model import calculate_enrollment_probability, BENCHMARK_ACCURACIES

# Initialize FastAPI application
app = FastAPI(title="SRCW Smart Student Engagement & Admission Support Platform")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database tables
init_db()

# ----------------- Pydantic Request Models -----------------

class StudentProfileRequest(BaseModel):
    phone: str
    name: str
    level: str = "UG"
    stream: str
    subjects: List[str]
    percentage: float
    career_interest: str = ""

class ChatRequest(BaseModel):
    level: str = "UG"
    stream: str = "General"
    subjects: List[str] = ["General"]
    percentage: float = 60.0
    query: str

class AdminLoginRequest(BaseModel):
    username: str
    password: str

class ApplicationRequest(BaseModel):
    phone: str
    course_name: str

# ----------------- Frontend Page Routes -----------------

@app.get("/", response_class=HTMLResponse)
def serve_index():
    path = Path("frontend/index.html")
    if not path.exists():
        raise HTTPException(status_code=404, detail="frontend/index.html not found")
    return HTMLResponse(content=path.read_text(encoding="utf-8"))

@app.get("/college", response_class=HTMLResponse)
def serve_college_portal():
    path = Path("frontend/college.html")
    if not path.exists():
        raise HTTPException(status_code=404, detail="frontend/college.html not found")
    return HTMLResponse(content=path.read_text(encoding="utf-8"))

# ----------------- Core API Endpoints -----------------

@app.post("/api/evaluate")
def check_courses(profile: StudentProfileRequest, db: Session = Depends(get_db)):
    # Auto-convert CGPA (<= 10) to percentage
    actual_percentage = profile.percentage * 10.0 if (0 < profile.percentage <= 10.0) else profile.percentage

    result = evaluate_eligibility(
        profile.level,
        profile.stream,
        profile.subjects,
        actual_percentage,
        profile.career_interest
    )

    # If cross-field validation or score floor returned an error
    if result.get("error"):
        return {
            "error": result["error"],
            "eligible_courses": []
        }

    # Extract valid courses safely
    eligible = result.get("courses", [])

    # Enrich courses with enrollment probability and live seats available
    for c in eligible:
        c["enrollment_probability"] = calculate_enrollment_probability(
            actual_percentage,
            45.0,
            c.get("match_score", 70.0)
        )
        quota = db.query(CourseQuota).filter(CourseQuota.course_name == c["course_name"]).first()
        c["seats_left"] = quota.available_seats if quota else 4

    clean_phone = profile.phone.strip()
    clean_stream = f"[{profile.level.upper()}] {profile.stream.strip()}"

    # Upsert student registration log
    student = db.query(StudentRecord).filter(StudentRecord.phone == clean_phone).first()

    if student:
        student.name = profile.name.strip()
        student.stream = clean_stream
        student.percentage = actual_percentage
        student.career_interest = profile.career_interest.strip()
        student.eligible_courses_count = len(eligible)
        student.updated_at = datetime.datetime.utcnow()
    else:
        student = StudentRecord(
            phone=clean_phone,
            name=profile.name.strip(),
            stream=clean_stream,
            percentage=actual_percentage,
            career_interest=profile.career_interest.strip(),
            eligible_courses_count=len(eligible),
            updated_at=datetime.datetime.utcnow()
        )
        db.add(student)

    db.commit()
    db.refresh(student)

    return {
        "error": None,
        "eligible_courses": eligible
    }

@app.post("/api/apply")
def apply_for_course(app_data: ApplicationRequest, db: Session = Depends(get_db)):
    quota = db.query(CourseQuota).filter(CourseQuota.course_name == app_data.course_name).first()
    if not quota:
        quota = CourseQuota(course_name=app_data.course_name, total_seats=60, available_seats=5)
        db.add(quota)

    if quota.available_seats > 0:
        quota.available_seats -= 1
    else:
        return {
            "status": "full",
            "message": "All current seats for this program are occupied. You are prioritized on the waiting list."
        }

    student = db.query(StudentRecord).filter(StudentRecord.phone == app_data.phone.strip()).first()
    if student:
        student.applied_course = app_data.course_name

    db.commit()
    return {
        "status": "success",
        "message": f"Admission application logged for {app_data.course_name}.",
        "remaining_seats": quota.available_seats
    }

@app.post("/api/chat")
def chat_guidance(chat_data: ChatRequest):
    reply = generate_guidance(
        level=chat_data.level,
        stream=chat_data.stream,
        subjects=chat_data.subjects,
        percentage=chat_data.percentage,
        query=chat_data.query
    )
    return {"reply": reply}

# ----------------- Admin & Analytics Endpoints -----------------

@app.post("/api/admin/login")
def admin_login(creds: AdminLoginRequest):
    if creds.username == "admin" and creds.password == "college2026":
        return {"status": "success", "message": "Authenticated"}
    raise HTTPException(status_code=401, detail="Invalid admin credentials")

@app.get("/api/college/analytics")
def get_analytics(db: Session = Depends(get_db)):
    total = db.query(StudentRecord).count()
    records = db.query(StudentRecord).order_by(StudentRecord.updated_at.desc()).all()

    # Stream aggregation
    stream_counts = {}
    for r in records:
        s = r.stream or "General"
        stream_counts[s] = stream_counts.get(s, 0) + 1

    recent_logs = [
        {
            "timestamp": r.updated_at.strftime("%Y-%m-%d %H:%M") if r.updated_at else "",
            "phone": r.phone,
            "name": r.name,
            "stream": r.stream,
            "percentage": r.percentage,
            "career_interest": r.career_interest or "General",
            "eligible_courses_count": r.eligible_courses_count,
            "applied_course": r.applied_course or "Not Applied"
        }
        for r in records[:50]
    ]

    return {
        "total": total,
        "chart_data": {
            "streams": list(stream_counts.keys()),
            "counts": list(stream_counts.values())
        },
        "recent_logs": recent_logs
    }

@app.get("/api/college/benchmarks")
def get_model_benchmarks():
    return {
        "selected_model": "Random Forest",
        "accuracies": BENCHMARK_ACCURACIES
    }

# ----------------- Data Export Routes (Safe Built-in CSV) -----------------

@app.get("/api/college/export-csv")
def export_csv(db: Session = Depends(get_db)):
    students = db.query(StudentRecord).order_by(StudentRecord.updated_at.desc()).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        "Timestamp", "Phone", "Student Name", "Academic Stream / Level",
        "Percentage / CGPA", "Target Career", "Eligible Courses Count", "Applied Course"
    ])
    
    for s in students:
        writer.writerow([
            s.updated_at.strftime("%Y-%m-%d %H:%M:%S") if s.updated_at else "",
            s.phone,
            s.name,
            s.stream,
            s.percentage,
            s.career_interest,
            s.eligible_courses_count,
            s.applied_course or "None"
        ])
        
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="student_guidance_report.csv"'}
    )

@app.get("/api/college/export-excel")
def export_excel(db: Session = Depends(get_db)):
    # Standard CSV fallback for clean compatibility
    return export_csv(db)