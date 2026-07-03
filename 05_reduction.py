"""
05_reduction.py
===============
Phase 5: Data Reduction
  - Remove irrelevant or redundant columns
  - Drop highly missing columns (>60% missing)
  - Drop near-zero variance columns
  - Justify every removal
"""

import pandas as pd
import numpy as np
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")

print("="*65)
print("  PHASE 5: DATA REDUCTION")
print("="*65)

gold = pd.read_csv(os.path.join(OUT_DIR, "gold_integrated.csv"))
print(f"\n  Input shape: {gold.shape}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: Remove columns with >60% missing
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1] Checking for highly missing columns (>60%)...")
missing_pct = gold.isnull().mean() * 100
high_missing = missing_pct[missing_pct > 60].index.tolist()

if high_missing:
    print(f"   Dropping (>60% missing): {high_missing}")
    gold.drop(columns=high_missing, inplace=True)
else:
    print("   None found.")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2: Remove near-zero variance columns (for numeric)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2] Checking near-zero variance numeric columns...")
num_cols = gold.select_dtypes(include=np.number).columns.tolist()
low_var = []
for col in num_cols:
    if gold[col].nunique() <= 1:
        low_var.append(col)
        print(f"   Dropping (constant): {col}")

if low_var:
    gold.drop(columns=low_var, inplace=True)
else:
    print("   None found.")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3: Remove redundant / metadata columns
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3] Removing metadata/redundant columns...")

TO_REMOVE = {
    "Source_Campus_File": "Redundant — Campus_ID and Campus_Name already identify the source.",
    "Upload_Date":        "Operational metadata, not relevant to analysis.",
    "Letter_Grade":       "Redundant — Grade (band) is more informative for ML.",
}

for col, reason in TO_REMOVE.items():
    if col in gold.columns:
        gold.drop(columns=[col], inplace=True)
        print(f"   Removed '{col}': {reason}")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4: Keep only analysis-ready columns
# ─────────────────────────────────────────────────────────────────────────────
FINAL_COLS = [
    "Student_ID","Full_Name","Gender","Date_of_Birth",
    "Campus_ID","Campus_Name",
    "Program","Level","Intake_Year",
    "Course_Code","Course_Title","Credits",
    "Assessment_Type","Mark","Grade",
    "Assessment_Date","Academic_Year","Semester",
    "Attendance_Rate",
]

# Keep only columns that exist
final_cols = [c for c in FINAL_COLS if c in gold.columns]
gold_reduced = gold[final_cols].copy()

print(f"\n  Output shape: {gold_reduced.shape}")
print(f"  Columns kept ({len(final_cols)}): {', '.join(final_cols)}")

# ─────────────────────────────────────────────────────────────────────────────
# JUSTIFICATION SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
print("\n  Column removal justifications:")
print(f"    High missing (>60%):    {high_missing if high_missing else 'None'}")
print(f"    Low variance:           {low_var if low_var else 'None'}")
print(f"    Redundant/metadata:     {list(TO_REMOVE.keys())}")

# ─────────────────────────────────────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────────────────────────────────────
out_path = os.path.join(OUT_DIR, "gold_reduced.csv")
gold_reduced.to_csv(out_path, index=False)
print(f"\n[SAVED] gold_reduced.csv  →  {gold_reduced.shape}")
print("✅ Phase 5 complete.")