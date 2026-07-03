"""
03_transformation.py
====================
Phase 3: Data Transformation
  - Scaling / Standardisation of continuous features
  - One-hot encoding of categorical features
  - Binning marks into performance bands
"""

import pandas as pd
import numpy as np
import os
from sklearn.preprocessing import StandardScaler, MinMaxScaler

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")

print("="*65)
print("  PHASE 3: DATA TRANSFORMATION")
print("="*65)

students    = pd.read_csv(os.path.join(OUT_DIR, "clean_students.csv"))
courses     = pd.read_csv(os.path.join(OUT_DIR, "clean_courses.csv"))
assessments = pd.read_csv(os.path.join(OUT_DIR, "clean_assessments.csv"))

# ─────────────────────────────────────────────────────────────────────────────
# 1. SCALING – continuous features
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1] Scaling continuous features...")

# Attendance_Rate → MinMax scaled (0–1)
scaler_minmax = MinMaxScaler()
assessments["Attendance_Rate_Scaled"] = scaler_minmax.fit_transform(
    assessments[["Attendance_Rate"]].fillna(assessments["Attendance_Rate"].median())
).round(4)

# Mark → Standard scaled (z-score) for ML use
scaler_std = StandardScaler()
assessments["Mark_Standardised"] = scaler_std.fit_transform(
    assessments[["Mark"]].fillna(assessments["Mark"].median())
).round(4)

print(f"   Attendance_Rate_Scaled range: "
      f"[{assessments['Attendance_Rate_Scaled'].min():.2f}, "
      f"{assessments['Attendance_Rate_Scaled'].max():.2f}]")
print(f"   Mark_Standardised mean: "
      f"{assessments['Mark_Standardised'].mean():.4f}  "
      f"std: {assessments['Mark_Standardised'].std():.4f}")

# ─────────────────────────────────────────────────────────────────────────────
# 2. BINNING – marks into performance bands
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2] Binning marks into performance bands...")

def mark_to_grade(mark):
    """Rwanda Polytechnic standard grading."""
    if pd.isna(mark):          return np.nan
    if mark < 50:              return "Fail"
    if mark < 60:              return "Pass"
    if mark < 70:              return "Credit"
    if mark < 80:              return "Merit"
    return                            "Distinction"

def mark_to_letter(mark):
    if pd.isna(mark):  return np.nan
    if mark >= 80:     return "A"
    if mark >= 70:     return "B"
    if mark >= 60:     return "C"
    if mark >= 50:     return "D"
    return                    "F"

assessments["Grade"]        = assessments["Mark"].apply(mark_to_grade)
assessments["Letter_Grade"] = assessments["Mark"].apply(mark_to_letter)

# Mark band using pd.cut
assessments["Mark_Band"] = pd.cut(
    assessments["Mark"],
    bins=[0, 49.99, 59.99, 69.99, 79.99, 100],
    labels=["Fail (0-49)","Pass (50-59)","Credit (60-69)","Merit (70-79)","Distinction (80-100)"],
    include_lowest=True
)

dist = assessments["Grade"].value_counts()
print("   Grade distribution:")
for grade, cnt in dist.items():
    pct = cnt / len(assessments) * 100
    print(f"    {grade:<15} {cnt:>5}  ({pct:.1f}%)")

# ─────────────────────────────────────────────────────────────────────────────
# 3. ONE-HOT ENCODING – categorical features
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3] One-hot encoding categorical features...")

# Encode on assessments dataset
encode_cols = ["Campus_Name", "Assessment_Type"]
for col in encode_cols:
    if col in assessments.columns:
        dummies = pd.get_dummies(assessments[col], prefix=col.lower(), drop_first=False)
        assessments = pd.concat([assessments, dummies.astype(int)], axis=1)
        print(f"   {col}: {dummies.shape[1]} dummy columns created")

# Program encoding on students
prog_dummies = pd.get_dummies(students["Program"], prefix="prog", drop_first=False)
students_enc = pd.concat([students, prog_dummies.astype(int)], axis=1)
print(f"   Program: {prog_dummies.shape[1]} dummy columns created (on students)")

# Level encoding
level_dummies = pd.get_dummies(students["Level"], prefix="level", drop_first=False)
students_enc  = pd.concat([students_enc, level_dummies.astype(int)], axis=1)

# ─────────────────────────────────────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────────────────────────────────────
assessments.to_csv(os.path.join(OUT_DIR, "silver_assessments_transformed.csv"), index=False)
students_enc.to_csv(os.path.join(OUT_DIR, "silver_students_transformed.csv"),   index=False)
courses.to_csv(     os.path.join(OUT_DIR, "silver_courses_transformed.csv"),    index=False)

# Combined silver dataset
silver = assessments.copy()
silver_out_path = os.path.join(OUT_DIR, "silver_transformed.csv")
silver.to_csv(silver_out_path, index=False)

print(f"\n[SAVED] silver_transformed.csv  →  {silver.shape[0]} rows × {silver.shape[1]} cols")
print("✅ Phase 3 complete.")