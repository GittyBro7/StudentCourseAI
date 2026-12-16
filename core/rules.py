import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "courses.json"

def load_courses():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def clean_text(val: str) -> str:
    if not val:
        return ""
    return str(val).lower().replace(".", "").replace("-", " ").strip()

def normalize_percentage(val: float) -> float:
    """Auto-converts CGPA (<= 10.0) to standard percentage."""
    if 0 < val <= 10.0:
        return round(val * 10.0, 1)
    return round(float(val), 1)

def normalize_stream(stream_str: str) -> str:
    s = clean_text(stream_str)
    if any(k in s for k in ["bio", "math", "sci", "pcm", "pcb", "physic", "chem", "computer science", "cs"]):
        return "Science"
    if any(k in s for k in ["com", "acc", "fin", "bus", "bcom", "bba"]):
        return "Commerce"
    if any(k in s for k in ["art", "hum", "lit", "english", "history"]):
        return "Arts"
    return stream_str.strip().title()

# Specific subject keyword buckets for deep cross-field validation
SCIENCE_SUBJECTS = {
    "physics", "chemistry", "biology", "maths", "mathematics", "computer science",
    "cs", "botany", "zoology", "biochemistry", "microbiology", "biotechnology"
}
COMMERCE_SUBJECTS = {
    "commerce", "accountancy", "accounts", "economics", "business maths",
    "business studies", "corporate secretaryship", "taxation", "auditing", "cost accounting"
}
ARTS_SUBJECTS = {
    "history", "political science", "literature", "english", "sociology", "psychology", "tamil"
}

# Heavy, high-rigor analytical & AI courses (Locked if percentage / CGPA < 50%)
HEAVY_SPECIALIZED_COURSES = {
    "BSC_CS_DA", "BSC_CS_AI", "MSC_CS", "MSC_DA", "MCA"
}

def detect_subject_stream(subjects: list[str]) -> str:
    sci_hits = sum(1 for s in subjects if any(k in s for k in SCIENCE_SUBJECTS))
    comm_hits = sum(1 for s in subjects if any(k in s for k in COMMERCE_SUBJECTS))
    arts_hits = sum(1 for s in subjects if any(k in s for k in ARTS_SUBJECTS))

    if sci_hits > comm_hits and sci_hits > arts_hits:
        return "science"
    if comm_hits > sci_hits and comm_hits > arts_hits:
        return "commerce"
    if arts_hits > sci_hits and arts_hits > comm_hits:
        return "arts"
    return "mixed"

def evaluate_eligibility(
    level: str,
    stream_or_degree: str,
    subjects_or_major: list[str],
    percentage: float,
    career_interest: str = ""
):
    courses = load_courses()
    target_level = level.strip().upper()  # 'UG' or 'PG'
    norm_pct = normalize_percentage(percentage)

    cleaned_input_stream = clean_text(stream_or_degree)
    normalized_stream_name = normalize_stream(stream_or_degree)
    cleaned_subjects = [clean_text(s) for s in subjects_or_major if s.strip()]
    cleaned_career = clean_text(career_interest)

    # -------------------------------------------------------------------------
    # 1. CROSS-FIELD CONTRADICTION & RELEVANCY CHECK (UG & PG)
    # -------------------------------------------------------------------------
    detected_stream = detect_subject_stream(cleaned_subjects)

    if target_level == "UG":
        stream_is_commerce = any(k in cleaned_input_stream for k in ["comm", "acc", "bus"])
        stream_is_science = any(k in cleaned_input_stream for k in ["sci", "bio", "math", "computer", "pcm", "pcb"])
        stream_is_arts = any(k in cleaned_input_stream for k in ["art", "hum", "lit"])

        if stream_is_commerce and detected_stream == "science":
            return {
                "error": "Invalid input combination: You selected a Commerce stream but entered Pure Science subjects (Physics/Chemistry). Please check the fields entered.",
                "courses": []
            }
        if stream_is_science and detected_stream == "commerce":
            return {
                "error": "Invalid input combination: You selected a Science stream but entered Commerce subjects (Accounts/Commerce). Please check the fields entered.",
                "courses": []
            }
        if stream_is_arts and detected_stream in ["science", "commerce"]:
            return {
                "error": "Invalid input combination: Your entered stream contradicts your subjects studied. Please check the fields entered.",
                "courses": []
            }

    elif target_level == "PG":
        has_cs_degree = any(k in cleaned_input_stream for k in ["cs", "computer", "bca", "it", "data"])
        has_comm_degree = any(k in cleaned_input_stream for k in ["commerce", "bcom", "bba", "corporate"])
        has_cs_subs = any(any(k in s for k in ["c++", "java", "python", "data structures", "dbms", "database", "web"]) for s in cleaned_subjects)
        has_comm_subs = any(any(k in s for k in ["accounting", "tax", "banking", "finance", "audit"]) for s in cleaned_subjects)

        if has_cs_degree and has_comm_subs and not has_cs_subs:
            return {
                "error": "Invalid input combination: Degree does not match the major subjects entered. Please check the fields entered.",
                "courses": []
            }
        if has_comm_degree and has_cs_subs and not has_comm_subs:
            return {
                "error": "Invalid input combination: Degree does not match the major subjects entered. Please check the fields entered.",
                "courses": []
            }

    # -------------------------------------------------------------------------
    # 2. COURSE EVALUATION PIPELINE
    # -------------------------------------------------------------------------
    eligible_courses = []

    # Absolute floor: candidate must have at least 40% aggregate
    if norm_pct < 40.0:
        return {
            "error": f"Minimum eligibility threshold is 40.0%. Your score of {norm_pct}% does not meet institutional requirements. Please check the fields entered.",
            "courses": []
        }

    for course in courses:
        cid = course.get("course_id", "")
        cname_clean = clean_text(course.get("course_name", ""))
        clevel = course.get("level", "UG").upper()

        # Check A: Level Check (UG vs PG)
        if clevel != target_level:
            continue

        # Check B: Heavy Course Threshold Rule (< 50% or CGPA < 5.0)
        # Heavy computing and specialized AI/DA courses are locked for below-average scores
        is_heavy_course = (
            cid in HEAVY_SPECIALIZED_COURSES
            or "data analytics" in cname_clean
            or "artificial intelligence" in cname_clean
        )
        if norm_pct < 50.0 and is_heavy_course:
            continue

        # Check C: Stream / Qualifying Degree Match
        allowed_streams = [clean_text(s) for s in course.get("allowed_streams", [])]
        stream_matches = False

        if "any" in allowed_streams or not allowed_streams:
            stream_matches = True
        else:
            # Check normalized stream (Science, Commerce, Arts)
            if clean_text(normalized_stream_name) in allowed_streams:
                stream_matches = True
            # Check direct degree/stream string
            for allowed in allowed_streams:
                if allowed in cleaned_input_stream or cleaned_input_stream in allowed:
                    stream_matches = True
                    break
            # Handle common discipline bridges
            if any(k in cleaned_input_stream for k in ["cs", "computer", "bca", "it", "data"]):
                if any(k in allowed for k in ["science", "computer", "bca", "it"]):
                    stream_matches = True
            if any(k in cleaned_input_stream for k in ["commerce", "bcom", "bba", "fin"]):
                if any(k in allowed for k in ["commerce", "bcom", "bba"]):
                    stream_matches = True

        if not stream_matches:
            continue

        # Check D: Mandatory Subject / Major Prerequisite Matching
        course_reqs = [clean_text(req) for req in course.get("required_any_subject", [])]
        subject_matched = False

        if not course_reqs:
            subject_matched = True
        else:
            search_pool = cleaned_subjects + [cleaned_input_stream, clean_text(normalized_stream_name)]
            for user_item in search_pool:
                for req in course_reqs:
                    if req in user_item or user_item in req or (len(user_item) >= 3 and user_item in req):
                        subject_matched = True
                        break
                if subject_matched:
                    break

        if not subject_matched:
            continue

        # Check E: Comprehensive Career Aspiration Consideration
        career_tracks = [clean_text(t) for t in course.get("career_tracks", [])]
        match_score = 70.0
        career_relevant = False

        if cleaned_career:
            # Direct career track keyword match
            if any(cleaned_career in t or t in cleaned_career for t in career_tracks):
                match_score = 95.0
                career_relevant = True
            else:
                # Semantic domain checks
                is_data_career = any(w in cleaned_career for w in ["data", "analyst", "analytics", "scientist", "statistics", "bi"])
                is_tech_career = any(w in cleaned_career for w in ["software", "developer", "coding", "programmer", "ai", "engineer", "machine learning"])
                is_bio_career = any(w in cleaned_career for w in ["bio", "pharma", "lab", "research", "medical", "clinic", "microbio"])
                is_fin_career = any(w in cleaned_career for w in ["ca", "accountant", "tax", "banking", "finance", "audit"])
                is_mgmt_career = any(w in cleaned_career for w in ["manager", "hr", "operations", "business", "marketing"])
                is_lit_career = any(w in cleaned_career for w in ["content", "writer", "editor", "journalism", "pr", "media"])

                if is_data_career and any(w in cname_clean for w in ["data", "analytics", "mathematics", "computer science"]):
                    match_score = 92.0
                    career_relevant = True
                elif is_tech_career and cid in ["BSC_CS", "BSC_CS_AI", "BSC_CS_DA", "BSC_IT", "BCA", "MCA", "MSC_CS"]:
                    match_score = 92.0
                    career_relevant = True
                elif is_bio_career and any(w in cname_clean for w in ["biochemistry", "microbiology", "biotechnology", "msc_biochem", "msc_microbio"]):
                    match_score = 92.0
                    career_relevant = True
                elif is_fin_career and any(w in cname_clean for w in ["commerce", "accounting", "finance", "mcom"]):
                    match_score = 92.0
                    career_relevant = True
                elif is_mgmt_career and ("business" in cname_clean or "bba" in cname_clean):
                    match_score = 92.0
                    career_relevant = True
                elif is_lit_career and "english" in cname_clean:
                    match_score = 92.0
                    career_relevant = True

        # If a specific career goal is provided and this course has zero relevance to it, filter it out
        if cleaned_career and not career_relevant:
            continue

        # Check F: Below-Average Score (< 50%) Handling
        is_below_avg = norm_pct < 50.0
        advice_note = course.get("advice_note", "")

        if is_below_avg:
            advice_note = f"⚠️ Below-Average Score Advisory: Your aggregate score ({norm_pct}%) is below 50%. Provisional counseling entry required. Specialized AI/DA tracks are reserved for 50%+."
            match_score = min(match_score, 70.0)

        eligible_courses.append({
            "course_id": course["course_id"],
            "course_name": course["course_name"],
            "level": course.get("level", "UG"),
            "category": course.get("stream_category", "General"),
            "match_score": min(match_score, 100.0),
            "is_below_average": is_below_avg,
            "advice_note": advice_note,
            "career_tracks": course.get("career_tracks", [])
        })

    eligible_courses.sort(key=lambda x: x["match_score"], reverse=True)
    return {"error": None, "courses": eligible_courses}