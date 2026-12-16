import random
import numpy as np
import pandas as pd
from pathlib import Path

# Set seed for exact academic reproducibility
random.seed(42)
np.random.seed(42)

NUM_RECORDS = 1200
OUTPUT_EXCEL = "synthetic_base_paper_1200.xlsx"
OUTPUT_CSV = "synthetic_base_paper_1200.csv"

# 1. Subject marks generator based on secondary stream profile (Upendran et al., 2016)
def generate_student_scores(stream_type):
    if stream_type == "MPC":  # Maths, Physics, Chemistry, Computer Science
        math = random.randint(45, 99)
        phys = random.randint(45, 98)
        chem = random.randint(42, 96)
        comp = random.randint(50, 100)
        bio = random.randint(35, 65)
    elif stream_type == "BiPC":  # Biology, Physics, Chemistry
        bio = random.randint(60, 99)
        chem = random.randint(55, 98)
        phys = random.randint(45, 92)
        comp = random.randint(35, 70)
        math = random.randint(35, 65)
    else:  # General Science / Applied Computing
        math = random.randint(50, 92)
        phys = random.randint(50, 90)
        chem = random.randint(50, 90)
        comp = random.randint(50, 92)
        bio = random.randint(40, 85)

    eng = random.randint(50, 98)
    return math, phys, chem, bio, comp, eng

# 2. Program mapping & academic success logic (Upendran et al., 2016)
def determine_course_and_success(math, phys, chem, bio, comp, eng):
    avg_score = (math + phys + chem + bio + comp + eng) / 6.0
    
    if comp >= 75 and math >= 60:
        course = "B.Sc Computer Science"
    elif math >= 75 and phys >= 65:
        course = "B.Sc Mathematics"
    elif phys >= 70 and math >= 60:
        course = "B.Sc Physics"
    elif chem >= 70 and bio >= 60:
        course = "B.Sc Chemistry"
    elif bio >= 70:
        course = "B.Sc Biotechnology"
    elif comp >= 55:
        course = "BCA"
    else:
        course = "B.Sc Information Technology"

    # Base Paper 1 Success/Failure metric
    success_probability = min(0.95, max(0.20, (avg_score - 40) / 55.0))
    success_failure = "Success" if random.random() < success_probability else "Failure"

    return course, success_failure, round(avg_score, 2)

# 3. Logistic Enrollment Propensity (Wu et al., 2023 formulation)
def compute_enrollment(avg_score, course):
    # Cutoff threshold reference
    base_cutoffs = {
        "B.Sc Computer Science": 60.0,
        "B.Sc Mathematics": 55.0,
        "B.Sc Physics": 50.0,
        "B.Sc Chemistry": 50.0,
        "B.Sc Biotechnology": 52.0,
        "BCA": 45.0,
        "B.Sc Information Technology": 50.0
    }
    cutoff = base_cutoffs.get(course, 50.0)
    score_margin = avg_score - cutoff
    
    # Continuous odds sigmoid from Wu et al.
    z = 0.06 * score_margin + np.random.normal(0, 0.45)
    prob = 1.0 / (1.0 + np.exp(-z))
    prob_pct = int(np.clip(prob * 100, 42, 98))
    
    # Target variable matching Wu et al. enrollment class balance (~65% enrolled)
    enrollment_status = "Enrolled" if random.random() < (prob_pct / 100.0) else "Not Enrolled"
    return prob_pct, enrollment_status

# Generate the 1,200 rows
records = []
streams = ["MPC", "BiPC", "General"]

for student_id in range(1001, 1001 + NUM_RECORDS):
    stream = random.choices(streams, weights=[0.45, 0.35, 0.20])[0]
    math, phys, chem, bio, comp, eng = generate_student_scores(stream)
    course, outcome, avg = determine_course_and_success(math, phys, chem, bio, comp, eng)
    odds, enroll_decision = compute_enrollment(avg, course)

    records.append({
        "Student_ID": student_id,
        "Stream_Track": stream,
        "Mathematics": math,
        "Physics": phys,
        "Chemistry": chem,
        "Biology": bio,
        "Computer_Science": comp,
        "English": eng,
        "Aggregate_Percentage": avg,
        "Assigned_Course": course,
        "Academic_Outcome": outcome,           # Base Paper 1 target (Upendran et al.)
        "Enrollment_Probability": odds,        # Base Paper 2 logistic odds (Wu et al.)
        "Enrollment_Status": enroll_decision   # Base Paper 2 target (Wu et al.)
    })

df = pd.DataFrame(records)

# Export to Excel (.xlsx) and CSV
df.to_excel(OUTPUT_EXCEL, index=False, engine="openpyxl")
df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")

print(f"Successfully generated {len(df)} records!")
print(f" Excel saved: {OUTPUT_EXCEL}")
print(f" CSV saved:   {OUTPUT_CSV}")