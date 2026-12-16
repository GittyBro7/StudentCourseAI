import datetime
from core.database import SessionLocal, init_db, StudentRecord

# Ensure tables exist
init_db()

db = SessionLocal()

# Realistic student logs across UG & PG
DATA_TO_SEED = [
    {
        "phone": "9842101122",
        "name": "Rupali G",
        "stream": "[UG] Commerce",
        "percentage": 89.0,
        "career_interest": "Chartered Accountant",
        "eligible_courses_count": 5,
        "applied_course": "B.Com Professional Accounting",
        "hours_ago": 72
    },
    {
        "phone": "9842212345",
        "name": "Dharanica S",
        "stream": "[UG] Science",
        "percentage": 92.5,
        "career_interest": "Data Analyst",
        "eligible_courses_count": 6,
        "applied_course": "B.Sc Computer Science with Data Analytics",
        "hours_ago": 60
    },
    {
        "phone": "9751034567",
        "name": "Ananya R",
        "stream": "[UG] Science",
        "percentage": 84.0,
        "career_interest": "Biochemist",
        "eligible_courses_count": 4,
        "applied_course": "B.Sc Biochemistry",
        "hours_ago": 48
    },
    {
        "phone": "9876543210",
        "name": "Kowsika R",
        "stream": "[PG] B.Sc Computer Science",
        "percentage": 86.0,
        "career_interest": "Data Analytics",
        "eligible_courses_count": 5,
        "applied_course": "M.Sc Data Analytics",
        "hours_ago": 36
    },
    {
        "phone": "9629876543",
        "name": "Keerthana B",
        "stream": "[PG] BCA",
        "percentage": 81.2,
        "career_interest": "Software Engineering",
        "eligible_courses_count": 4,
        "applied_course": "MCA",
        "hours_ago": 24
    },
    {
        "phone": "9486321456",
        "name": "Harini T",
        "stream": "[UG] Arts",
        "percentage": 82.5,
        "career_interest": "Content Strategist",
        "eligible_courses_count": 3,
        "applied_course": "BA English Literature",
        "hours_ago": 16
    },
    {
        "phone": "9751234890",
        "name": "Swathi P",
        "stream": "[UG] Science",
        "percentage": 44.0,
        "career_interest": "Software Developer",
        "eligible_courses_count": 2,
        "applied_course": "B.Sc Computer Science",
        "hours_ago": 8
    },
    {
        "phone": "9500123987",
        "name": "Sneha K",
        "stream": "[UG] Commerce",
        "percentage": 76.0,
        "career_interest": "Business Manager",
        "eligible_courses_count": 4,
        "applied_course": "BBA",
        "hours_ago": 3
    }
]

now = datetime.datetime.utcnow()

for item in DATA_TO_SEED:
    existing = db.query(StudentRecord).filter(StudentRecord.phone == item["phone"]).first()
    t = now - datetime.timedelta(hours=item["hours_ago"])
    if not existing:
        record = StudentRecord(
            phone=item["phone"],
            name=item["name"],
            stream=item["stream"],
            percentage=item["percentage"],
            career_interest=item["career_interest"],
            eligible_courses_count=item["eligible_courses_count"],
            applied_course=item["applied_course"],
            created_at=t,
            updated_at=t
        )
        db.add(record)

db.commit()
print("Database successfully seeded with historical student records!")
db.close()