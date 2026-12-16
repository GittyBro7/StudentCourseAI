import pickle
import numpy as np
import pandas as pd
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# 1. Load the 1,200-record dataset
CSV_PATH = Path("synthetic_base_paper_1200.csv")
EXCEL_PATH = Path("synthetic_base_paper_1200.xlsx")

if CSV_PATH.exists():
    print(f"Loading dataset from {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH)
elif EXCEL_PATH.exists():
    print(f"Loading dataset from {EXCEL_PATH}...")
    df = pd.read_excel(EXCEL_PATH)
else:
    raise FileNotFoundError("Could not find synthetic_base_paper_1200.csv or .xlsx. Run generate_base_dataset_1200.py first!")

print(f"Dataset successfully loaded with {len(df)} records.\n")

# =====================================================================
# PART 1: MODULE 4 — COURSE RECOMMENDATION CLASSIFIER (Upendran et al.)
# =====================================================================
print("--- [1/2] Training Module 4: Course Recommendation Engine ---")

# Feature columns: 12th standard subject marks
feature_cols = ["Mathematics", "Physics", "Chemistry", "Biology", "Computer_Science", "English"]
X_course = df[feature_cols].values
y_course_raw = df["Assigned_Course"].values

# Encode course names to indices
unique_courses = sorted(list(df["Assigned_Course"].unique()))
course_to_idx = {c: i for i, c in enumerate(unique_courses)}
idx_to_course = {i: c for i, c in enumerate(unique_courses)}
y_course = np.array([course_to_idx[c] for c in y_course_raw])

# Stratified Train/Test Split (80/20)
X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(
    X_course, y_course, test_size=0.20, random_state=42, stratify=y_course
)

# Benchmark baseline models
dt = DecisionTreeClassifier(random_state=42).fit(X_train_c, y_train_c)
knn = KNeighborsClassifier(n_neighbors=5).fit(X_train_c, y_train_c)
lr = LogisticRegression(max_iter=1000, random_state=42).fit(X_train_c, y_train_c)

# Champion model: Random Forest (100 estimators)
rf_course_model = RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42)
rf_course_model.fit(X_train_c, y_train_c)

acc_rf = accuracy_score(y_test_c, rf_course_model.predict(X_test_c)) * 100
acc_dt = accuracy_score(y_test_c, dt.predict(X_test_c)) * 100
acc_knn = accuracy_score(y_test_c, knn.predict(X_test_c)) * 100
acc_lr = accuracy_score(y_test_c, lr.predict(X_test_c)) * 100

print(f"  Random Forest Accuracy (Champion): {acc_rf:.2f}%")
print(f"  Decision Tree Accuracy:            {acc_dt:.2f}%")
print(f"  KNN Accuracy:                      {acc_knn:.2f}%")
print(f"  Logistic Regression Accuracy:      {acc_lr:.2f}%")

# Save the trained Random Forest course model and mappings
with open(DATA_DIR / "trained_course_rf.pkl", "wb") as f:
    pickle.dump({
        "model": rf_course_model,
        "course_to_idx": course_to_idx,
        "idx_to_course": idx_to_course,
        "features": feature_cols
    }, f)
print("  Saved: data/trained_course_rf.pkl\n")

# =====================================================================
# PART 2: MODULE 6 — STACKING ENSEMBLE ENROLLMENT PREDICTOR (Wu et al. & Krstić et al.)
# =====================================================================
print("--- [2/2] Training Module 6: Stacking Ensemble Enrollment Predictor ---")

# Features for enrollment: Academic percentage and continuous odds indicator
X_enroll = df[["Aggregate_Percentage", "Enrollment_Probability"]].values
# Target: 1 = Enrolled, 0 = Not Enrolled
y_enroll = (df["Enrollment_Status"] == "Enrolled").astype(int).values

X_train_e, X_test_e, y_train_e, y_test_e = train_test_split(
    X_enroll, y_enroll, test_size=0.20, random_state=42, stratify=y_enroll
)

# Stacking Ensemble: Base models (RF, Gradient Boosting) + Meta-Learner (Logistic Regression)
base_learners = [
    ("rf", RandomForestClassifier(n_estimators=50, max_depth=4, random_state=42)),
    ("gb", GradientBoostingClassifier(n_estimators=50, max_depth=3, learning_rate=0.05, random_state=42))
]
meta_learner = LogisticRegression(random_state=42)

stacking_model = StackingClassifier(
    estimators=base_learners,
    final_estimator=meta_learner,
    cv=5
)
stacking_model.fit(X_train_e, y_train_e)

enroll_preds = stacking_model.predict(X_test_e)
enroll_probs = stacking_model.predict_proba(X_test_e)[:, 1]

acc_enroll = accuracy_score(y_test_e, enroll_preds) * 100
auc_enroll = roc_auc_score(y_test_e, enroll_probs)

print(f"  Stacking Ensemble Accuracy: {acc_enroll:.2f}%")
print(f"  Stacking Ensemble ROC-AUC:  {auc_enroll:.4f}")

# Save the trained Stacking Ensemble model
with open(DATA_DIR / "trained_stacking_enrollment.pkl", "wb") as f:
    pickle.dump(stacking_model, f)
print("  Saved: data/trained_stacking_enrollment.pkl\n")

print("=====================================================================")
print("Model training complete! Serialized weights saved in /data directory.")
print("=====================================================================")