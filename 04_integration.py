"""
04_integration.py
=================
Phase 4: Data Integration
  - Merge Students ↔ Courses ↔ Assessments across all 3 campuses
  - Resolve conflicts: name spellings, course code mismatches
  - Produce gold_integrated.csv
"""

import pandas as pd
import numpy as np
import os
import re

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")

print("="*65)
print("  PHASE 4: DATA INTEGRATION")
print("="*65)

students    = pd.read_csv(os.path.join(OUT_DIR, "clean_students.csv"))
courses     = pd.read_csv(os.path.join(OUT_DIR, "clean_courses.csv"))
assessments = pd.read_csv(os.path.join(OUT_DIR, "clean_assessments.csv"))

print(f"\n  Input sizes:")
print(f"    Students:    {len(students)} rows")
print(f"    Courses:     {len(courses)} rows")
print(f"    Assessments: {len(assessments)} rows")

# ─────────────────────────────────────────────────────────────────────────────
# 1. CONFLICT RESOLUTION — Student names
#    Same Student_ID across campuses (transfer students) might have diff name spellings
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1] Resolving student name conflicts...")

# Find Student_IDs appearing in multiple campuses
campus_per_student = students.groupby("Student_ID")["Campus_ID"].nunique()
multi_campus = campus_per_student[campus_per_student > 1]
print(f"   Students across multiple campuses: {len(multi_campus)}")

# Resolution: for each Student_ID, keep the first (earliest upload) name
students_dedup = (
    students.sort_values("Upload_Date")
            .groupby("Student_ID", as_index=False)
            .first()
)
print(f"   Students after cross-campus dedup: {len(students_dedup)}")

# ─────────────────────────────────────────────────────────────────────────────
# 2. CONFLICT RESOLUTION — Course codes
#    Standardise already done in Phase 2, but let's confirm and build master list
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2] Building master course catalogue...")

def clean_code(val):
    if pd.isna(val): return np.nan
    return re.sub(r"[^A-Z0-9]", "", str(val).upper().strip())

courses["Course_Code"] = courses["Course_Code"].apply(clean_code)
courses.dropna(subset=["Course_Code"], inplace=True)

# Master catalogue: unique course codes with their canonical attributes
master_courses = (
    courses.groupby("Course_Code", as_index=False)
           .agg({
               "Course_Title": "first",
               "Program":      "first",
               "Credits":      "first",
               "Level":        "first",
           })
)
print(f"   Unique course codes in master catalogue: {len(master_courses)}")

# ─────────────────────────────────────────────────────────────────────────────
# 3. MERGE: Assessments ← Students (by Student_ID + Campus_ID)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3] Merging assessments with student profiles...")

assessments["Course_Code"] = assessments["Course_Code"].apply(clean_code)

# Left join: keep all assessments, bring in student info
merged = assessments.merge(
    students_dedup[[
        "Student_ID","Full_Name","Gender","Date_of_Birth",
        "Program","Level","Intake_Year",
        "Campus_ID","Campus_Name",
    ]],
    on=["Student_ID"],
    how="left",
    suffixes=("_assess","_student"),
)

# Resolve duplicate Campus columns
if "Campus_ID_assess" in merged.columns:
    merged["Campus_ID"]   = merged["Campus_ID_assess"].fillna(merged["Campus_ID_student"])
    merged["Campus_Name"] = merged["Campus_Name_assess"].fillna(merged["Campus_Name_student"])
    merged.drop(columns=["Campus_ID_assess","Campus_ID_student",
                          "Campus_Name_assess","Campus_Name_student"],
                errors="ignore", inplace=True)

print(f"   Rows after student merge: {len(merged)}")
missing_student = merged["Full_Name"].isna().sum()
print(f"   Assessments with no student match: {missing_student} "
      f"({missing_student/len(merged)*100:.1f}%)")

# ─────────────────────────────────────────────────────────────────────────────
# 4. MERGE: Add course details (from master catalogue)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[4] Merging with master course catalogue...")

merged = merged.merge(
    master_courses[["Course_Code","Course_Title","Credits"]],
    on="Course_Code",
    how="left",
)

missing_course = merged["Course_Title"].isna().sum()
print(f"   Rows after course merge: {len(merged)}")
print(f"   Assessments with no course match: {missing_course} "
      f"({missing_course/len(merged)*100:.1f}%)")

# ─────────────────────────────────────────────────────────────────────────────
# 5. FINAL SCHEMA ALIGNMENT — gold field order
# ─────────────────────────────────────────────────────────────────────────────
print("\n[5] Aligning to gold schema...")

GOLD_COLS = [
    "Student_ID","Full_Name","Gender","Date_of_Birth",
    "Campus_ID","Campus_Name",
    "Program","Level","Intake_Year",
    "Course_Code","Course_Title","Credits",
    "Assessment_Type","Mark","Grade","Letter_Grade",
    "Assessment_Date","Academic_Year","Semester",
    "Attendance_Rate",
    "Source_Campus_File","Upload_Date",
]

# Add grade columns that may not exist yet (computed in Phase 3)
if "Grade" not in merged.columns:
    def mark_to_grade(m):
        if pd.isna(m): return np.nan
        if m < 50: return "Fail"
        if m < 60: return "Pass"
        if m < 70: return "Credit"
        if m < 80: return "Merit"
        return "Distinction"
    merged["Grade"] = merged["Mark"].apply(mark_to_grade)

if "Letter_Grade" not in merged.columns:
    def mark_to_letter(m):
        if pd.isna(m): return np.nan
        if m >= 80: return "A"
        if m >= 70: return "B"
        if m >= 60: return "C"
        if m >= 50: return "D"
        return "F"
    merged["Letter_Grade"] = merged["Mark"].apply(mark_to_letter)

# Select only columns that exist
available_cols = [c for c in GOLD_COLS if c in merged.columns]
gold = merged[available_cols].copy()

# Final deduplication at gold level
dup_keys = ["Student_ID","Course_Code","Academic_Year","Semester","Assessment_Type"]
gold_dups = gold.duplicated(subset=dup_keys).sum()
gold.drop_duplicates(subset=dup_keys, keep="first", inplace=True)
print(f"   Final duplicates removed: {gold_dups}")

print(f"\n  Gold dataset: {gold.shape[0]} rows × {gold.shape[1]} columns")
print(f"  Missing values remaining:")
for col in gold.columns:
    miss = gold[col].isna().sum()
    if miss > 0:
        pct = miss / len(gold) * 100
        print(f"    {col:<30} {miss:>5}  ({pct:.1f}%)")

# ─────────────────────────────────────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────────────────────────────────────
gold_path = os.path.join(OUT_DIR, "gold_integrated.csv")
gold.to_csv(gold_path, index=False)
print(f"\n[SAVED] gold_integrated.csv  →  {gold.shape}")
print("✅ Phase 4 complete.")