# 🎓 StudentCourseAI — AI-Powered Student Course Recommendation & Career Guidance System

An end-to-end academic advising and enrollment forecasting platform developed for **Sri Ramakrishna College of Arts & Science for Women (SRCW), Coimbatore** (Department of Computer Science — M.Sc. Data Analytics).

StudentCourseAI combines deterministic prerequisite validation, supervised machine learning course matching, quantitative enrollment probability scoring, and a Gemini-powered conversational counselor into a unified web portal for both students and college administrators.

---

## ✨ Key Features

- **Dual-Level Academic Intake (UG & PG):** Supports post-12th undergraduate applicants and post-degree postgraduate applicants across Computing, Commerce, Management, Life Sciences, and Humanities.
- **Deterministic Prerequisite & Eligibility Engine (`core/rules.py`):** Filters valid degree programs against stream rules, subject requirements, and minimum percentage/CGPA cutoffs to eliminate cross-stream misconceptions (e.g., Commerce + Computer Applications students qualifying for BCA/MCA pathways).
- **Machine Learning Course Recommender (`core/ml_model.py`):** Multi-class **Random Forest Classifier** (100 estimators) benchmarked at **94.00% accuracy** against Decision Tree (88.00%), KNN (85.00%), and Logistic Regression (83.00%).
- **Enrollment Probability Forecasting:** Continuous enrollment likelihood scoring ($P_{\text{enroll}}$) adapted from Wu et al. (2023) using qualification score margins and career track alignment.
- **Conversational AI Career Counselor (`core/chatbot.py`):** Grounded in the institutional course catalog (`data/courses.json`) via the **Google GenAI SDK (Gemini)** with resilient offline catalog fallbacks.
- **Real-Time Seat Quota & Application Workflow:** Phone-keyed student profile upserts, one-click admission applications, and live seat decrementing persisted in SQLite (`SQLAlchemy ORM`).
- **College Admin Analytics Portal (`/college`):** Credential-protected dashboard featuring interactive **Chart.js** visualizations and one-click **CSV / Excel (`.xlsx`)** report exports via Pandas and OpenPyXL.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend & API** | Python 3.11+, FastAPI, Uvicorn, Pydantic |
| **Machine Learning & Data** | Scikit-learn, NumPy, Pandas, OpenPyXL |
| **Generative AI** | Google GenAI SDK (`gemini-2.5-flash` / `gemini-3.8-flash`) |
| **Database & ORM** | SQLite, SQLAlchemy |
| **Frontend & Visualization** | HTML5, CSS3, Bootstrap 5.3, Chart.js |

---

## 📁 Project Structure

```text
StudentCourseAI/
├── core/
│   ├── __init__.py
│   ├── chatbot.py          # Gemini AI counselor + offline catalog fallback
│   ├── database.py         # SQLAlchemy models (StudentRecord, CourseQuota)
│   ├── ml_model.py         # Random Forest recommender & enrollment probability
│   └── rules.py            # Deterministic eligibility & fuzzy subject matching
├── data/
│   ├── courses.json        # UG/PG course catalog, cutoffs & career tracks
│   ├── student_training_data.csv
│   └── *.pkl               # Trained model artifacts
├── frontend/
│   ├── index.html          # Student portal & floating AI counselor chat
│   └── college.html        # Admin analytics dashboard & Excel export
├── main.py                 # FastAPI server & REST API endpoints
├── generate_dataset.py     # Synthetic student dataset generator
├── train_from_1200.py      # Model training & benchmarking script
├── seed_data.py            # Initial seat quota & sample data seeder
├── requirements.txt        # Python dependencies
└── .gitignore              # Excludes .env, venv/, and local SQLite DB

