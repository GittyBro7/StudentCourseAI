import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./student_advisor.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class StudentRecord(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    stream = Column(String, nullable=False)
    percentage = Column(Float, nullable=False)
    career_interest = Column(String, nullable=True)
    eligible_courses_count = Column(Integer, default=0)
    applied_course = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class CourseQuota(Base):
    __tablename__ = "course_quotas"

    id = Column(Integer, primary_key=True, index=True)
    course_name = Column(String, unique=True, index=True, nullable=False)
    total_seats = Column(Integer, default=60)
    available_seats = Column(Integer, default=6)  # Default low number to create initial buzz

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    # Initialize default low quotas for realistic urgency
    default_courses = [
        "B.Sc Computer Science", "BCA (Bachelor of Computer Applications)",
        "B.Sc Computer Science with Data Analytics", "B.Sc Computer Science (AI)",
        "B.Sc Mathematics", "B.Sc Biochemistry", "B.Sc Microbiology",
        "B.Com (General)", "B.Com in Computer Applications", "BBA (Bachelor of Business Administration)",
        "MCA (Master of Computer Applications)", "M.Sc Data Analytics", "M.Sc Computer Science"
    ]
    for c in default_courses:
        exists = db.query(CourseQuota).filter(CourseQuota.course_name == c).first()
        if not exists:
            db.add(CourseQuota(course_name=c, total_seats=60, available_seats=5))
    db.commit()
    db.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()