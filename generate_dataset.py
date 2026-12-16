import csv
import random
from pathlib import Path

# Create data directory if not exists
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
FILE_PATH = DATA_DIR / "student_training_data.csv"

# Domain definitions matching our system rules
UG_DOMAINS = [
    # 1. Tech & Data Science (Above 50%)
    {
        "stream": "Science",
        "subjects": "physics, chemistry, maths, computer science",
        "pct_range": (55.0, 95.0),
        "careers": ["data scientist", "data analyst", "machine learning engineer"],
        "target": "BSC_CS_DA"
    },
    {
        "stream": "Science",
        "subjects": "physics, chemistry, maths, computer science",
        "pct_range": (55.0, 95.0),
        "careers": ["ai engineer", "software developer", "full stack developer"],
        "target": "BSC_CS_AI"
    },
    # 2. Tech (Score < 50% - Foundational Relief)
    {
        "stream": "Science",
        "subjects": "physics, chemistry, maths, computer science",
        "pct_range": (40.0, 49.9),
        "careers": ["software developer", "programmer", "web designer"],
        "target": "BSC_CS"
    },
    {
        "stream": "Commerce",
        "subjects": "commerce, accountancy, economics, computer applications",
        "pct_range": (42.0, 49.9),
        "careers": ["programmer", "application support", "it executive"],
        "target": "BCA"
    },
    # 3. Life Sciences
    {
        "stream": "Science",
        "subjects": "physics, chemistry, biology, maths",
        "pct_range": (52.0, 92.0),
        "careers": ["clinical researcher", "biochemist", "lab analyst"],
        "target": "BSC_BIOCHEM"
    },
    {
        "stream": "Science",
        "subjects": "physics, chemistry, biology, computer science",
        "pct_range": (50.0, 90.0),
        "careers": ["microbiologist", "food analyst", "research assistant"],
        "target": "BSC_MICROBIO"
    },
    # 4. Pure Mathematics
    {
        "stream": "Science",
        "subjects": "physics, chemistry, maths, biology",
        "pct_range": (55.0, 96.0),
        "careers": ["statistician", "actuary", "operations analyst"],
        "target": "BSC_MATH"
    },
    # 5. Commerce & Accounting
    {
        "stream": "Commerce",
        "subjects": "commerce, accountancy, economics, business maths",
        "pct_range": (50.0, 94.0),
        "careers": ["chartered accountant", "auditor", "tax consultant"],
        "target": "BCOM_PA"
    },
    {
        "stream": "Commerce",
        "subjects": "commerce, accountancy, economics, computer applications",
        "pct_range": (50.0, 92.0),
        "careers": ["financial analyst", "investment consultant", "banker"],
        "target": "BCOM_AF"
    },
    {
        "stream": "Commerce",
        "subjects": "commerce, accountancy, economics, business studies",
        "pct_range": (45.0, 88.0),
        "careers": ["banker", "accountant", "tax consultant"],
        "target": "BCOM_GEN"
    },
    # 6. Management & Arts
    {
        "stream": "Commerce",
        "subjects": "commerce, accountancy, economics, business studies",
        "pct_range": (45.0, 90.0),
        "careers": ["business manager", "hr manager", "marketing executive"],
        "target": "BBA"
    },
    {
        "stream": "Arts",
        "subjects": "english literature, history, political science, sociology",
        "pct_range": (45.0, 90.0),
        "careers": ["content strategist", "journalist", "copywriter", "editor"],
        "target": "BA_ENG"
    }
]

PG_DOMAINS = [
    # PG Tech (Above 50%)
    {
        "degree": "B.Sc Computer Science",
        "subjects": "data structures, python, dbms, algorithms",
        "pct_range": (55.0, 95.0),
        "careers": ["data scientist", "big data engineer", "analytics consultant"],
        "target": "MSC_DA"
    },
    {
        "degree": "BCA",
        "subjects": "java, web development, c++, software engineering",
        "pct_range": (50.0, 92.0),
        "careers": ["software architect", "cloud engineer", "lead developer"],
        "target": "MCA"
    },
    {
        "degree": "B.Sc Computer Science",
        "subjects": "c++, operating systems, computer networks, java",
        "pct_range": (52.0, 90.0),
        "careers": ["research engineer", "systems programmer"],
        "target": "MSC_CS"
    },
    # PG Life Sciences
    {
        "degree": "B.Sc Biochemistry",
        "subjects": "molecular biology, immunology, enzymology, genetics",
        "pct_range": (50.0, 92.0),
        "careers": ["senior biochemist", "pharma scientist", "clinical investigator"],
        "target": "MSC_BIOCHEM"
    },
    {
        "degree": "B.Sc Microbiology",
        "subjects": "virology, bacteriology, microbial genetics, immunology",
        "pct_range": (50.0, 92.0),
        "careers": ["senior microbiologist", "quality assurance lead", "virologist"],
        "target": "MSC_MICROBIO"
    },
    # PG Commerce & Literature
    {
        "degree": "B.Com",
        "subjects": "corporate accounting, financial management, cost accounting",
        "pct_range": (50.0, 90.0),
        "careers": ["chief financial officer", "audit manager", "tax advisor"],
        "target": "MCOM_CA"
    },
    {
        "degree": "BA English",
        "subjects": "british literature, literary criticism, linguistics, journalism",
        "pct_range": (50.0, 92.0),
        "careers": ["senior editor", "public relations manager", "media strategist"],
        "target": "MA_ENG"
    }
]

def generate_entries(total_count=200):
    random.seed(42)
    rows = []
    
    # 130 UG entries, 70 PG entries = 200 total
    ug_count = 130
    pg_count = 70

    for _ in range(ug_count):
        profile = random.choice(UG_DOMAINS)
        pct = round(random.uniform(*profile["pct_range"]), 1)
        career = random.choice(profile["careers"])
        rows.append({
            "level": "UG",
            "stream_or_degree": profile["stream"],
            "subjects": profile["subjects"],
            "percentage": pct,
            "career_interest": career,
            "target_course": profile["target"]
        })

    for _ in range(pg_count):
        profile = random.choice(PG_DOMAINS)
        pct = round(random.uniform(*profile["pct_range"]), 1)
        career = random.choice(profile["careers"])
        rows.append({
            "level": "PG",
            "stream_or_degree": profile["degree"],
            "subjects": profile["subjects"],
            "percentage": pct,
            "career_interest": career,
            "target_course": profile["target"]
        })

    random.shuffle(rows)

    with open(FILE_PATH, mode="w", newline="", encoding="utf-8") as f:
        fieldnames = ["level", "stream_or_degree", "subjects", "percentage", "career_interest", "target_course"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} validated entries in '{FILE_PATH}' successfully.")

if __name__ == "__main__":
    generate_entries(200)