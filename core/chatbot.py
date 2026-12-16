import os
import json
import re
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=ROOT_DIR / ".env")

DATA_PATH = ROOT_DIR / "data" / "courses.json"
COURSES_RAW = []
COURSE_CATALOG_SUMMARY = ""

if DATA_PATH.exists():
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            COURSES_RAW = json.load(f)
            COURSE_CATALOG_SUMMARY = "\n".join([
                f"- Program: {c['course_name']} ({c.get('level', 'UG')}) | Category: {c.get('stream_category')} | Tracks: {', '.join(c.get('career_tracks', []))} | Guidance: {c.get('advice_note')}"
                for c in COURSES_RAW
            ])
    except Exception as e:
        print(f"Warning reading courses.json: {e}")

SYSTEM_INSTRUCTION = f"""
You are the Senior Academic Counselor at Sri Ramakrishna College of Arts and Science for Women (SRCW).

Catalog Reference:
{COURSE_CATALOG_SUMMARY}

STRICT RULE:
Address ONLY the specific subject or degree asked by the student.
- If asked about Biochemistry: Discuss Clinical Diagnostics, Pharmaceutical Labs, Food Research, Biotech, and M.Sc Biochemistry.
- If asked about Microbiology: Discuss Diagnostic Labs, Quality Control, Virology, Industrial Fermentation, and M.Sc Microbiology.
- If asked about Mathematics: Discuss Data Analytics, Statistics, Actuarial Science, Banking, Operations, and M.Sc Math/Data.
- If asked about BBA: Discuss Business Management, HR, Marketing, Operations, and MBA.
- If asked about Computer Science / IT / BCA: Discuss Software Development, Web Dev, Cloud, and MCA/M.Sc CS.
- If asked about Commerce: Discuss CA, Auditing, Corporate Accounting, and M.Com.
- If asked about English: Discuss Content Writing, Media, Publishing, PR, and MA English.

Format responses with:
1. Direct Program Verdict (Sentence 1)
2. Immediate Career Job Roles (Bullet points with •)
3. Higher Studies & Career Ladder
4. Top Hiring Sectors
"""

def generate_offline_catalog_guidance(query: str) -> str:
    q = query.lower()
    
    # Priority keyword mapping to prevent generic word ("science") misdirection
    KEYWORD_MAPPING = [
        (["biochem", "biochemistry"], "BSC_BIOCHEM"),
        (["microbio", "microbiology"], "BSC_MICROBIO"),
        (["math", "maths", "mathematics"], "BSC_MATH"),
        (["data analytics", "data science", "data analyst"], "BSC_CS_DA"),
        (["ai", "artificial intelligence"], "BSC_CS_AI"),
        (["bba", "business admin", "management"], "BBA"),
        (["english", "literature", "ba eng"], "BA_ENG"),
        (["bca", "computer application"], "BCA"),
        (["information technology", "bsc it"], "BSC_IT"),
        (["accounting", "finance", "bcom af"], "BCOM_AF"),
        (["professional accounting", "bcom pa", "ca"], "BCOM_PA"),
        (["commerce", "bcom"], "BCOM_GEN"),
        (["computer science", "cs"], "BSC_CS"),
        (["mca"], "MCA"),
        (["msc cs"], "MSC_CS"),
        (["msc da"], "MSC_DA"),
    ]

    matched_cid = None
    for keywords, cid in KEYWORD_MAPPING:
        if any(re.search(rf"\b{re.escape(k)}\b", q) or k in q for k in keywords):
            matched_cid = cid
            break

    matched = None
    if matched_cid:
        matched = next((c for c in COURSES_RAW if c.get("course_id") == matched_cid), None)

    if not matched:
        # Fallback to direct name match only on distinctive words
        for c in COURSES_RAW:
            cname = c.get("course_name", "").lower()
            distinctive_tokens = [w for w in cname.split() if w not in ["b.sc", "bcom", "ba", "msc", "m.sc", "science", "arts", "in", "and", "of"]]
            if any(tok in q for tok in distinctive_tokens):
                matched = c
                break

    if matched:
        tracks = "\n".join([f"• {t}" for t in matched.get("career_tracks", [])])
        return (
            f"Career Pathways for {matched['course_name']} ({matched.get('level', 'UG')}):\n\n"
            f"• Program Overview:\n  {matched.get('advice_note')}\n\n"
            f"• Key Career Opportunities & Job Roles:\n{tracks}\n\n"
            f"• Higher Education Progression / Career Ladder:\n"
            f"  - Postgraduate degree in {matched.get('stream_category')}\n"
            f"  - Industry-aligned certifications and internships\n\n"
            f"• Core Hiring Sectors: Top corporate recruiters and diagnostic/research firms recruiting directly from SRCW."
        )

    return (
        f"Career Guidance for '{query}':\n\n"
        "• Academic Matching: Please review the courses listed on the left for eligibility cutoffs and prerequisites.\n"
        "• Next Steps: Contact the SRCW Admissions Office or consult department faculty for curriculum details."
    )

def generate_guidance(level: str, stream: str, subjects: list[str], percentage: float, query: str):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        load_dotenv(dotenv_path=ROOT_DIR / ".env")
        api_key = os.getenv("GEMINI_API_KEY")

    if not api_key or api_key.strip() == "":
        return generate_offline_catalog_guidance(query)

    user_prompt = f"""
Student Academic Context:
- Level: {level}
- Stream / Degree: {stream}
- Aggregate: {percentage}%

Student's Question:
"{query}"

Provide career paths and guidance for the specific subject/program asked in the question.
"""

    # Failover models
    CANDIDATE_MODELS = ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-2.5-pro"]
    try:
        client = genai.Client(api_key=api_key)
        for model_id in CANDIDATE_MODELS:
            try:
                response = client.models.generate_content(
                    model=model_id,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.2
                    )
                )
                if response and response.text:
                    return response.text
            except Exception as err:
                print(f"Model {model_id} error ({err}). Trying next model...")
                continue
    except Exception as e:
        print(f"GenAI Client setup error: {e}")

    return generate_offline_catalog_guidance(query)