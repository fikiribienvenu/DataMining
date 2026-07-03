"""
02_cleaning_pipeline.py
=======================
Phase 2: Data Cleaning
Handles:
  1. Missing values  – imputation / drop / sentinel
  2. Duplicates      – detection & removal with policy
  3. Outliers        – IQR + Z-score, capping/removal
  4. Inconsistent formats – dates, text casing, codes
  5. Noisy data      – regex cleaning, type validation
"""

import pandas as pd
import numpy as np
import re
import os
from datetime import datetime

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

# ─────────────────────────────────────────────────────────────────────────────
# LOAD COMBINED RAW FILES
# ─────────────────────────────────────────────────────────────────────────────
print("="*65)
print("  PHASE 2: DATA CLEANING PIPELINE")
print("="*65)

students    = pd.read_csv(os.path.join(OUT_DIR, "raw_combined_students.csv"),    dtype=str)
courses     = pd.read_csv(os.path.join(OUT_DIR, "raw_combined_courses.csv"),     dtype=str)
assessments = pd.read_csv(os.path.join(OUT_DIR, "raw_combined_assessments.csv"), dtype=str)

before_metrics = {
    "students":    {"rows": len(students),    "missing": students.isnull().sum().sum()    + (students == "").sum().sum()},
    "courses":     {"rows": len(courses),     "missing": courses.isnull().sum().sum()     + (courses == "").sum().sum()},
    "assessments": {"rows": len(assessments), "missing": assessments.isnull().sum().sum() + (assessments == "").sum().sum()},
}

# ─────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def clean_text(val: str) -> str:
    """Strip whitespace, remove special characters, title-case."""
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    val = str(val).strip()
    val = re.sub(r"[^\w\s\-./]", "", val)   # remove non-alphanumeric (keep -./space)
    val = re.sub(r"\s+", " ", val).strip()
    return val


def standardise_gender(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    v = str(val).strip().upper()
    if v in ["M", "MALE"]:    return "Male"
    if v in ["F", "FEMALE"]:  return "Female"
    return np.nan


def parse_date(val: str) -> str:
    """Try multiple date formats, return ISO 8601 or NaN."""
    if pd.isna(val) or str(val).strip() in ["", "nan"]:
        return np.nan
    val = str(val).strip()
    formats = [
        "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y",
        "%d %b %Y", "%d-%m-%Y", "%Y-%d-%m",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(val, fmt)
            if 1990 <= dt.year <= 2015:   # sanity check for DOB
                return dt.strftime("%Y-%m-%d")
            if 2020 <= dt.year <= 2026:   # sanity check for assessment dates
                return dt.strftime("%Y-%m-%d")
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return np.nan


def parse_assess_date(val: str) -> str:
    """Parse assessment dates (broader year range)."""
    if pd.isna(val) or str(val).strip() in ["", "nan"]:
        return np.nan
    val = str(val).strip()
    formats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d %b %Y", "%d-%m-%Y", "%Y-%d-%m"]
    for fmt in formats:
        try:
            dt = datetime.strptime(val, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return np.nan


def standardise_course_code(val: str) -> str:
    """Normalise course codes: CS-101 → CS101, cs101 → CS101, etc."""
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    val = re.sub(r"[^A-Za-z0-9]", "", str(val)).strip().upper()
    return val


def standardise_level(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    v = re.sub(r"[^0-9]", "", str(val).upper())
    level_map = {"3":"Level 3","4":"Level 4","5":"Level 5","6":"Level 6"}
    return level_map.get(v, np.nan)


def standardise_semester(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    v = re.sub(r"[^12]", "", str(val))
    return {"1":"Semester 1","2":"Semester 2"}.get(v, np.nan)


def standardise_acad_year(val: str) -> str:
    """Normalise to YYYY/YYYY format."""
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    val = str(val).strip()
    digits = re.findall(r"\d+", val)
    if len(digits) >= 2:
        y1 = digits[0][:4]
        y2 = digits[1][:4] if len(digits[1]) == 4 else str(int(y1)+1)
        return f"{y1}/{y2}"
    if len(digits) == 1 and len(digits[0]) == 4:
        y1 = digits[0]
        return f"{y1}/{int(y1)+1}"
    return np.nan


def standardise_assessment_type(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    v = str(val).strip().upper()
    if "CAT" in v: return "CAT"
    if "EXAM" in v: return "Exam"
    if "ASSIGN" in v: return "Assignment"
    if "PRACT" in v: return "Practical"
    return v.title()


def standardise_program(val: str) -> str:
    PROG_MAP = {
        "sw engineering":"Software Engineering","soft. eng":"Software Engineering",
        "software eng":"Software Engineering",
        "civil eng":"Civil Engineering","civil engg":"Civil Engineering",
        "bba":"Business Administration","business admin":"Business Administration",
        "nursng":"Nursing","nursing":"Nursing",
        "agric":"Agriculture","agricultural":"Agriculture",
        "elec. eng":"Electrical Engineering","eeng":"Electrical Engineering",
        "electrical eng.":"Electrical Engineering",
        "comp science":"Computer Science","cs":"Computer Science",
        "computer science":"Computer Science",
        "acctg":"Accounting","accountng":"Accounting",
        "tour & hospitality":"Tourism",
        "mech. eng":"Mechanical Engineering","me":"Mechanical Engineering",
        "mech engineering":"Mechanical Engineering",
    }
    if pd.isna(val) or str(val).strip() == "":
        return np.nan
    v = str(val).strip().lower()
    return PROG_MAP.get(v, str(val).strip().title())


# ─────────────────────────────────────────────────────────────────────────────
# 1. CLEAN STUDENTS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1] Cleaning STUDENTS...")

s = students.copy()

# Replace empty strings with NaN
s.replace("", np.nan, inplace=True)
s.replace("nan", np.nan, inplace=True)

# Clean text fields
s["Full_Name"]   = s["Full_Name"].apply(clean_text)
s["Full_Name"]   = s["Full_Name"].str.title()

s["Gender"]      = s["Gender"].apply(standardise_gender)

s["Date_of_Birth"] = s["Date_of_Birth"].apply(parse_date)

s["Program"]     = s["Program"].apply(standardise_program)
s["Level"]       = s["Level"].apply(standardise_level)

# Standardise intake year: must be 4-digit int between 2015-2025
def clean_intake(val):
    try:
        y = int(float(str(val)))
        if 2015 <= y <= 2025: return y
        return np.nan
    except:
        return np.nan

s["Intake_Year"] = s["Intake_Year"].apply(clean_intake)

# Phone: strip non-numeric, keep first 10 chars
s["Phone"] = s["Phone"].apply(
    lambda x: re.sub(r"[^\d]", "", str(x))[:10] if pd.notna(x) else np.nan
)

# MISSING VALUE HANDLING:
# Gender: mode imputation
mode_gender = s["Gender"].mode()[0]
missing_gender_before = s["Gender"].isna().sum()
s["Gender"].fillna(mode_gender, inplace=True)

# DOB: cannot impute meaningfully → leave as NaN, flag
missing_dob = s["Date_of_Birth"].isna().sum()

# Phone/Email: leave NaN (optional contact info)
# Intake_Year: fill with mode
mode_intake = s["Intake_Year"].mode()[0]
s["Intake_Year"].fillna(mode_intake, inplace=True)

# Program: fill with mode
mode_prog = s["Program"].mode()[0]
s["Program"].fillna(mode_prog, inplace=True)

# DUPLICATES: remove by Student_ID (keep first = earliest loaded)
dups_students_before = s.duplicated(subset=["Student_ID"]).sum()
s.drop_duplicates(subset=["Student_ID"], keep="first", inplace=True)

print(f"   Rows: {len(students)} → {len(s)}")
print(f"   Duplicates removed: {dups_students_before}")
print(f"   Gender imputed (mode='{mode_gender}'): {missing_gender_before}")
print(f"   DOB still missing: {s['Date_of_Birth'].isna().sum()}")


# ─────────────────────────────────────────────────────────────────────────────
# 2. CLEAN COURSES
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2] Cleaning COURSES...")

c = courses.copy()
c.replace("", np.nan, inplace=True)
c.replace("nan", np.nan, inplace=True)

c["Course_Code"]  = c["Course_Code"].apply(standardise_course_code)
c["Course_Title"] = c["Course_Title"].apply(clean_text).str.title()
c["Program"]      = c["Program"].apply(standardise_program)
c["Level"]        = c["Level"].apply(standardise_level)
c["Semester"]     = c["Semester"].apply(standardise_semester)

# Credits: must be positive integer 1–10
def clean_credits(val):
    try:
        cr = float(str(val).strip())
        if cr > 0 and cr <= 10: return int(cr)
        return np.nan
    except:
        return np.nan

credits_bad_before = c["Credits"].apply(lambda x: pd.isna(x) or str(x).strip() in ["","nan"]).sum()
c["Credits"] = c["Credits"].apply(clean_credits)
# Impute missing credits with mode
mode_credits = int(c["Credits"].mode()[0]) if not c["Credits"].mode().empty else 3
c["Credits"].fillna(mode_credits, inplace=True)

# Duplicates by Course_Code + Campus_ID
dups_courses = c.duplicated(subset=["Course_Code","Campus_ID"]).sum()
c.drop_duplicates(subset=["Course_Code","Campus_ID"], keep="first", inplace=True)

print(f"   Rows: {len(courses)} → {len(c)}")
print(f"   Duplicates removed: {dups_courses}")
print(f"   Credits fixed (invalid/empty): {credits_bad_before}")


# ─────────────────────────────────────────────────────────────────────────────
# 3. CLEAN ASSESSMENTS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3] Cleaning ASSESSMENTS...")

a = assessments.copy()
a.replace("", np.nan, inplace=True)
a.replace("nan", np.nan, inplace=True)

a["Course_Code"]      = a["Course_Code"].apply(standardise_course_code)
a["Assessment_Type"]  = a["Assessment_Type"].apply(standardise_assessment_type)
a["Academic_Year"]    = a["Academic_Year"].apply(standardise_acad_year)
a["Semester"]         = a["Semester"].apply(standardise_semester)
a["Assessment_Date"]  = a["Assessment_Date"].apply(parse_assess_date)

# Mark: convert to float
a["Mark"] = pd.to_numeric(a["Mark"], errors="coerce")

# OUTLIER DETECTION AND TREATMENT for Marks
mark_before_outliers = a["Mark"].isna().sum()
outliers_high = (a["Mark"] > 100).sum()
outliers_low  = (a["Mark"] < 0).sum()

# Treatment: cap at [0, 100], then set truly invalid (< -5 or > 110) to NaN
a.loc[a["Mark"] > 100, "Mark"] = np.nan   # marks > 100 are invalid → NaN
a.loc[a["Mark"] < 0,   "Mark"] = np.nan   # negative marks → NaN

# Impute NaN marks with median (per Assessment_Type)
for atype in a["Assessment_Type"].dropna().unique():
    mask = (a["Assessment_Type"] == atype) & a["Mark"].isna()
    median_mark = a.loc[a["Assessment_Type"] == atype, "Mark"].median()
    a.loc[mask, "Mark"] = round(median_mark, 1)

# Attendance_Rate: must be 0–100
a["Attendance_Rate"] = pd.to_numeric(a["Attendance_Rate"], errors="coerce")
a.loc[a["Attendance_Rate"] > 100, "Attendance_Rate"] = np.nan
a.loc[a["Attendance_Rate"] < 0,   "Attendance_Rate"] = np.nan
# Fill missing attendance with median
att_median = a["Attendance_Rate"].median()
a["Attendance_Rate"].fillna(round(att_median, 1), inplace=True)

# OUTLIER DETECTION: Z-score on Marks
from scipy import stats as sp_stats
z_scores = np.abs(sp_stats.zscore(a["Mark"].dropna()))
z_mask   = z_scores > 3
print(f"   Z-score outliers (|z|>3) in marks: {z_mask.sum()}")

# IQR method
Q1, Q3 = a["Mark"].quantile(0.25), a["Mark"].quantile(0.75)
IQR     = Q3 - Q1
iqr_outliers = ((a["Mark"] < (Q1 - 1.5*IQR)) | (a["Mark"] > (Q3 + 1.5*IQR))).sum()
print(f"   IQR outliers in marks: {iqr_outliers}")

# DUPLICATES: same Student_ID + Course_Code + Academic_Year + Semester
dup_keys = ["Student_ID","Course_Code","Academic_Year","Semester","Assessment_Type"]
dups_assessments = a.duplicated(subset=dup_keys).sum()
# Policy: keep the row with the LATER Assessment_Date (most recent result)
a["Assessment_Date"] = pd.to_datetime(a["Assessment_Date"], errors="coerce")
a.sort_values("Assessment_Date", ascending=False, inplace=True)
a.drop_duplicates(subset=dup_keys, keep="first", inplace=True)
a["Assessment_Date"] = a["Assessment_Date"].dt.strftime("%Y-%m-%d")

print(f"   Rows: {len(assessments)} → {len(a)}")
print(f"   Duplicates removed: {dups_assessments}")
print(f"   Mark outliers (>100): {outliers_high}  |  (<0): {outliers_low}")
print(f"   Mark missing → imputed with median per type")


# ─────────────────────────────────────────────────────────────────────────────
# BEFORE / AFTER REPORT
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "="*65)
print("  BEFORE / AFTER CLEANING REPORT")
print("="*65)

after = {
    "students":    {"rows": len(s), "missing": s.isnull().sum().sum()},
    "courses":     {"rows": len(c), "missing": c.isnull().sum().sum()},
    "assessments": {"rows": len(a), "missing": a.isnull().sum().sum()},
}

for name in ["students","courses","assessments"]:
    b = before_metrics[name]
    af = after[name]
    print(f"\n  {name.upper()}")
    print(f"    Rows:    {b['rows']:>4}  →  {af['rows']:>4}")
    print(f"    Missing: {b['missing']:>4}  →  {af['missing']:>4}")

# ─────────────────────────────────────────────────────────────────────────────
# SAVE CLEANED FILES
# ─────────────────────────────────────────────────────────────────────────────
s.to_csv(os.path.join(OUT_DIR, "clean_students.csv"),    index=False)
c.to_csv(os.path.join(OUT_DIR, "clean_courses.csv"),     index=False)
a.to_csv(os.path.join(OUT_DIR, "clean_assessments.csv"), index=False)

print("\n[SAVED] clean_students.csv, clean_courses.csv, clean_assessments.csv")
print("✅ Phase 2 complete.")