"""
01_load_and_profile.py
======================
Phase 1: Data Collection & Loading
- Loads all 9 raw CSV files from 3 campuses
- Adds metadata (Source_Campus_File, Campus_ID)
- Profiles each dataset: shape, dtypes, missing counts, sample rows
"""

import pandas as pd
import numpy as np
import os
import json

RAW_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "raw_data")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

CAMPUSES = {"Huye":"CAM001", "Kigali":"CAM002", "Musanze":"CAM003"}
TABLES   = ["students", "courses", "assessments"]

# ─────────────────────────────────────────────────────────────────────────────
# LOAD
# ─────────────────────────────────────────────────────────────────────────────
datasets: dict[str, dict[str, pd.DataFrame]] = {t: {} for t in TABLES}

for campus, cid in CAMPUSES.items():
    for table in TABLES:
        fname = f"{table}_{campus.lower()}.csv"
        fpath = os.path.join(RAW_DIR, fname)
        df = pd.read_csv(fpath, dtype=str)   # load everything as string to preserve raw values
        df["Source_Campus_File"] = fname
        df["Campus_ID"]          = cid
        datasets[table][campus]  = df
        print(f"[LOADED] {fname:35s}  shape={df.shape}")

# ─────────────────────────────────────────────────────────────────────────────
# PROFILE FUNCTION
# ─────────────────────────────────────────────────────────────────────────────
def profile(df: pd.DataFrame, name: str) -> dict:
    report = {
        "name":      name,
        "rows":      len(df),
        "columns":   len(df.columns),
        "dtypes":    df.dtypes.astype(str).to_dict(),
        "missing":   df.isnull().sum().to_dict(),
        "missing_pct": (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
        "empty_str": {col: int((df[col].astype(str).str.strip() == "").sum())
                      for col in df.columns},
        "duplicates": int(df.duplicated().sum()),
        "sample_rows": df.head(3).to_dict(orient="records"),
    }
    return report

# ─────────────────────────────────────────────────────────────────────────────
# PROFILE ALL + PRINT SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
all_profiles = []

print("\n" + "="*70)
print("  DATA PROFILING SUMMARY")
print("="*70)

for table in TABLES:
    combined = pd.concat(datasets[table].values(), ignore_index=True)
    rpt = profile(combined, f"ALL_CAMPUSES_{table.upper()}")
    all_profiles.append(rpt)

    print(f"\n{'─'*60}")
    print(f"  Table: {table.upper()}  |  Total rows: {rpt['rows']}  |  Columns: {rpt['columns']}")
    print(f"{'─'*60}")

    miss_data = {k: v for k, v in rpt["missing_pct"].items() if v > 0}
    empty_data = {k: v for k, v in rpt["empty_str"].items()
                  if v > 0 and k not in miss_data}

    if miss_data:
        print("  Missing values (%):")
        for col, pct in sorted(miss_data.items(), key=lambda x: -x[1]):
            print(f"    {col:<30} {pct:>6.1f}%")
    if empty_data:
        print("  Empty strings:")
        for col, cnt in sorted(empty_data.items(), key=lambda x: -x[1]):
            pct = cnt / rpt["rows"] * 100
            print(f"    {col:<30} {pct:>6.1f}%  ({cnt} rows)")

    print(f"  Duplicated rows: {rpt['duplicates']}")

# Per-campus breakdown
print("\n" + "="*70)
print("  PER-CAMPUS ROW COUNTS")
print("="*70)
for table in TABLES:
    print(f"\n  {table.upper()}:")
    for campus, df in datasets[table].items():
        print(f"    {campus:<10}  {len(df):>5} rows")

# Save combined raw files for next phase
for table in TABLES:
    combined = pd.concat(datasets[table].values(), ignore_index=True)
    out_path = os.path.join(OUT_DIR, f"raw_combined_{table}.csv")
    combined.to_csv(out_path, index=False)
    print(f"\n[SAVED] raw_combined_{table}.csv  →  {out_path}")

# Save profile report as JSON
profile_path = os.path.join(OUT_DIR, "profiling_report.json")
with open(profile_path, "w") as f:
    json.dump(all_profiles, f, indent=2, default=str)
print(f"[SAVED] profiling_report.json")

print("\n✅ Phase 1 complete.")