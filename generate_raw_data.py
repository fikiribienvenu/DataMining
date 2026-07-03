"""
generate_raw_data.py
====================
Generates realistic messy raw datasets for Rwanda Polytechnic campuses:
  - Huye Campus
  - Kigali Campus
  - Musanze Campus

Each campus produces 3 files:
  1. students_{campus}.csv
  2. courses_{campus}.csv
  3. assessments_{campus}.csv

All files contain intentional data quality issues as required by the assignment.
"""

import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Lookup data ───────────────────────────────────────────────────────────────
CAMPUSES = {
    "Huye":    "CAM001",
    "Kigali":  "CAM002",
    "Musanze": "CAM003",
}

PROGRAMS = ["Software Engineering", "Civil Engineering", "Business Administration",
            "Nursing", "Agriculture", "Electrical Engineering", "Computer Science",
            "Accounting", "Tourism", "Mechanical Engineering"]

PROG_VARIANTS = {
    "Software Engineering":    ["Software Engineering", "SW Engineering", "software engineering", "Soft. Eng"],
    "Civil Engineering":       ["Civil Engineering", "Civil Eng", "CIVIL ENGINEERING", "civil engg"],
    "Business Administration": ["Business Administration", "Business Admin", "BBA", "business administration"],
    "Nursing":                 ["Nursing", "nursing", "NURSING", "Nursng"],
    "Agriculture":             ["Agriculture", "Agric", "AGRICULTURE", "agricultural"],
    "Electrical Engineering":  ["Electrical Engineering", "Elec. Eng", "EEng", "Electrical Eng."],
    "Computer Science":        ["Computer Science", "Comp Science", "CS", "computer science"],
    "Accounting":              ["Accounting", "ACCOUNTING", "Accountng", "Acctg"],
    "Tourism":                 ["Tourism", "TOURISM", "tourism", "Tour & Hospitality"],
    "Mechanical Engineering":  ["Mechanical Engineering", "Mech. Eng", "ME", "mech engineering"],
}

FIRST_NAMES = ["Mutoni", "Uwimana", "Habimana", "Niyonzima", "Mukamana",
               "Iradukunda", "Bizimana", "Uwera", "Gasana", "Nshimiyimana",
               "Kayitesi", "Manzi", "Uwineza", "Ndayisaba", "Gahire",
               "Tuyishime", "Ishimwe", "Rukundo", "Muhire", "Ingabire"]

LAST_NAMES  = ["Mugisha", "Niyomukiza", "Kamanzi", "Uwimana", "Ntirenganya",
               "Habimana", "Bizimungu", "Nsanzimana", "Hakizimana", "Umubyeyi",
               "Nzabahimana", "Ndagijimana", "Twagirayezu", "Gashumba", "Sebazungu"]

COURSE_CODES_BASE = {
    "Software Engineering": ["SE101","SE102","SE201","SE202","SE301","SE302","SE401","SE402"],
    "Civil Engineering":    ["CE101","CE102","CE201","CE202","CE301","CE302","CE401","CE402"],
    "Business Administration":["BA101","BA102","BA201","BA202","BA301","BA302","BA401","BA402"],
    "Nursing":              ["NU101","NU102","NU201","NU202","NU301","NU302","NU401","NU402"],
    "Agriculture":          ["AG101","AG102","AG201","AG202","AG301","AG302","AG401","AG402"],
    "Electrical Engineering":["EE101","EE102","EE201","EE202","EE301","EE302","EE401","EE402"],
    "Computer Science":     ["CS101","CS102","CS201","CS202","CS301","CS302","CS401","CS402"],
    "Accounting":           ["AC101","AC102","AC201","AC202","AC301","AC302","AC401","AC402"],
    "Tourism":              ["TO101","TO102","TO201","TO202","TO301","TO302","TO401","TO402"],
    "Mechanical Engineering":["ME101","ME102","ME201","ME202","ME301","ME302","ME401","ME402"],
}

COURSE_TITLES = {
    "SE101":"Intro to Programming","SE102":"Web Development Basics","SE201":"Database Systems",
    "SE202":"Software Design","SE301":"Mobile Development","SE302":"Cloud Computing",
    "SE401":"Capstone Project","SE402":"Software Testing",
    "CE101":"Engineering Maths","CE102":"Structural Analysis","CE201":"Fluid Mechanics",
    "CE202":"Geotechnics","CE301":"Transportation Eng","CE302":"Environmental Eng",
    "CE401":"Design Project","CE402":"Construction Management",
    "BA101":"Principles of Management","BA102":"Marketing Fundamentals","BA201":"Financial Accounting",
    "BA202":"Business Statistics","BA301":"Strategic Management","BA302":"Human Resources",
    "BA401":"Research Project","BA402":"Entrepreneurship",
    "NU101":"Anatomy & Physiology","NU102":"Pharmacology","NU201":"Clinical Nursing",
    "NU202":"Mental Health","NU301":"Community Health","NU302":"Obstetrics",
    "NU401":"Nursing Research","NU402":"Leadership in Nursing",
    "AG101":"Crop Science","AG102":"Animal Science","AG201":"Soil Science",
    "AG202":"Agribusiness","AG301":"Food Processing","AG302":"Irrigation",
    "AG401":"Farm Management","AG402":"Extension Services",
    "EE101":"Circuit Theory","EE102":"Digital Electronics","EE201":"Power Systems",
    "EE202":"Control Systems","EE301":"Telecommunications","EE302":"Renewable Energy",
    "EE401":"Electrical Design","EE402":"Project Work",
    "CS101":"Intro to CS","CS102":"Algorithms","CS201":"Operating Systems",
    "CS202":"Computer Networks","CS301":"Artificial Intelligence","CS302":"Cybersecurity",
    "CS401":"CS Research","CS402":"Big Data",
    "AC101":"Financial Accounting I","AC102":"Cost Accounting","AC201":"Taxation",
    "AC202":"Audit & Assurance","AC301":"Advanced Accounting","AC302":"Public Finance",
    "AC401":"Accounting Research","AC402":"Forensic Accounting",
    "TO101":"Tourism Principles","TO102":"Hospitality Management","TO201":"Travel Operations",
    "TO202":"Event Management","TO301":"Eco-tourism","TO302":"Tour Guiding",
    "TO401":"Tourism Research","TO402":"International Tourism",
    "ME101":"Engineering Drawing","ME102":"Thermodynamics","ME201":"Fluid Power",
    "ME202":"Manufacturing Processes","ME301":"Machine Design","ME302":"Maintenance Eng",
    "ME401":"Mechanical Project","ME402":"HVAC Systems",
}

def random_date(start_year=1995, end_year=2005):
    start = datetime(start_year, 1, 1)
    end   = datetime(end_year, 12, 31)
    return (start + timedelta(days=random.randint(0, (end-start).days))).strftime("%Y-%m-%d")

def messy_date(date_str):
    """Return date in various messy formats."""
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    fmt = random.choice(["ISO","DMY_slash","MDY_slash","monthname","reverse_wrong"])
    if fmt == "ISO":          return dt.strftime("%Y-%m-%d")
    if fmt == "DMY_slash":    return dt.strftime("%d/%m/%Y")
    if fmt == "MDY_slash":    return dt.strftime("%m/%d/%Y")
    if fmt == "monthname":    return dt.strftime("%d %b %Y")
    if fmt == "reverse_wrong":return dt.strftime("%Y-%d-%m")

def messy_phone():
    """Generate phone numbers in various formats."""
    digits = "".join([str(random.randint(0,9)) for _ in range(9)])
    fmt = random.choice(["plain","dashes","spaces","prefix"])
    if fmt == "plain":   return "07" + digits[:8]
    if fmt == "dashes":  return f"07{digits[:2]}-{digits[2:5]}-{digits[5:8]}"
    if fmt == "spaces":  return f"07{digits[:2]} {digits[2:5]} {digits[5:8]}"
    if fmt == "prefix":  return f"+25078{digits[:7]}"

def noisy_name(name):
    """Add noise to a name."""
    noise = random.random()
    if noise < 0.05: return name + "  "            # trailing spaces
    if noise < 0.10: return name.lower()
    if noise < 0.15: return name.upper()
    if noise < 0.18: return name + "@#"            # special chars
    if noise < 0.20: return name.replace("a","@")  # typo
    return name


# ─────────────────────────────────────────────────────────────────────────────
# STUDENT DATA
# ─────────────────────────────────────────────────────────────────────────────
def generate_students(campus_name: str, campus_id: str, n: int = 80) -> pd.DataFrame:
    records = []
    prefix  = campus_id[-1]  # 1, 2, or 3
    programs_subset = random.sample(PROGRAMS, 6)

    for i in range(1, n + 1):
        sid     = f"RP{prefix}{str(i).zfill(4)}"
        fname   = noisy_name(random.choice(FIRST_NAMES))
        lname   = noisy_name(random.choice(LAST_NAMES))
        full_nm = f"{fname} {lname}"
        prog    = random.choice(programs_subset)
        prog_disp = random.choice(PROG_VARIANTS[prog])

        dob_clean = random_date(1995, 2003)
        dob       = messy_date(dob_clean) if random.random() > 0.1 else dob_clean

        rec = {
            "Student_ID":        sid,
            "Full_Name":         full_nm,
            "Gender":            random.choice(["Male","Female","M","F","male","female",""])
                                 if random.random() > 0.05 else "",
            "Date_of_Birth":     dob if random.random() > 0.08 else "",
            "Phone":             messy_phone() if random.random() > 0.12 else "",
            "Email":             f"{fname.lower().strip()}.{lname.lower().strip()}@rp.ac.rw"
                                 if random.random() > 0.06 else "",
            "Program":           prog_disp,
            "Level":             random.choice(["Level 3","Level 4","Level 5","Level 6",
                                               "L3","L4","L5","LEVEL 3"]),
            "Intake_Year":       random.choice([2020,2021,2022,2023,"2020","2021","2022"]),
            "Campus_ID":         campus_id,
            "Campus_Name":       campus_name,
            "Source_Campus_File":f"students_{campus_name.lower()}.csv",
            "Upload_Date":       datetime.now().strftime("%Y-%m-%d"),
        }
        records.append(rec)

    df = pd.DataFrame(records)

    # Inject duplicates (same Student_ID, different name)
    dup_idx = random.sample(range(len(df)), 5)
    dups = df.iloc[dup_idx].copy()
    dups["Full_Name"] = dups["Full_Name"].apply(lambda x: x.lower())
    df = pd.concat([df, dups], ignore_index=True)

    # Inject outlier / invalid intake years
    df.loc[random.sample(range(len(df)), 3), "Intake_Year"] = 1899

    # Shuffle
    return df.sample(frac=1, random_state=42).reset_index(drop=True)


# ─────────────────────────────────────────────────────────────────────────────
# COURSE DATA
# ─────────────────────────────────────────────────────────────────────────────
def generate_courses(campus_name: str, campus_id: str) -> pd.DataFrame:
    records = []
    for prog in PROGRAMS:
        codes = COURSE_CODES_BASE[prog][:6]
        for code in codes:
            # Add code format variants
            code_disp = random.choice([
                code, code.replace("0","-0"), code.lower(),
                code[:2]+"-"+code[2:], code + " "
            ])
            rec = {
                "Course_Code":    code_disp,
                "Course_Title":   COURSE_TITLES.get(code, "Unknown Course") + (
                                   "  " if random.random() < 0.05 else ""),
                "Program":        random.choice(PROG_VARIANTS[prog]),
                "Credits":        random.choice([3,3,3,4,5,-1,"three",""])
                                  if random.random() > 0.1 else random.choice([3,4,5]),
                "Semester":       random.choice(["Sem 1","Sem 2","S1","S2","Semester 1",1,2]),
                "Level":          random.choice(["Level 3","Level 4","Level 5","Level 6"]),
                "Campus_ID":      campus_id,
                "Campus_Name":    campus_name,
                "Source_Campus_File": f"courses_{campus_name.lower()}.csv",
                "Upload_Date":    datetime.now().strftime("%Y-%m-%d"),
            }
            records.append(rec)

    df = pd.DataFrame(records)
    return df


# ─────────────────────────────────────────────────────────────────────────────
# ASSESSMENT DATA
# ─────────────────────────────────────────────────────────────────────────────
def generate_assessments(campus_name: str, campus_id: str,
                          student_ids: list, n_per_student: int = 4) -> pd.DataFrame:
    records = []
    prefix = campus_id[-1]
    start_date = datetime(2022, 1, 15)
    end_date   = datetime(2025, 6, 30)

    for sid in student_ids:
        prog = random.choice(PROGRAMS)
        codes = COURSE_CODES_BASE[prog][:n_per_student]
        for code in codes:
            mark_base = random.gauss(65, 18)
            # Inject outliers: marks > 100 or negative
            mark = mark_base
            if random.random() < 0.04: mark = random.uniform(101, 150)
            if random.random() < 0.03: mark = random.uniform(-20, -1)

            assess_date = start_date + timedelta(
                days=random.randint(0, (end_date - start_date).days)
            )
            assess_date_str = messy_date(assess_date.strftime("%Y-%m-%d")) \
                              if random.random() > 0.1 else assess_date.strftime("%Y-%m-%d")

            atype = random.choice(["CAT","Exam","EXAM","exam","Cat","Assignment",
                                   "assignment","ASSIGNMENT","Practical"])

            acad_year = random.choice(["2022/2023","2023/2024","2024/2025",
                                       "2022-2023","2023-24","2024/25"])

            rec = {
                "Student_ID":      sid,
                "Course_Code":     random.choice([code, code.lower(),
                                                  code.replace("0","-0"), code+" "]),
                "Assessment_Type": atype,
                "Mark":            round(mark, 1) if random.random() > 0.07 else "",
                "Academic_Year":   acad_year,
                "Semester":        random.choice(["Sem 1","Sem 2","1","2","S1","S2"]),
                "Assessment_Date": assess_date_str,
                "Attendance_Rate": round(random.uniform(50, 100), 1)
                                   if random.random() > 0.15 else "",
                "Campus_ID":       campus_id,
                "Campus_Name":     campus_name,
                "Source_Campus_File": f"assessments_{campus_name.lower()}.csv",
                "Upload_Date":     datetime.now().strftime("%Y-%m-%d"),
            }
            records.append(rec)

    df = pd.DataFrame(records)

    # Inject duplicate results (same student, course, year, semester)
    dup_idx = random.sample(range(len(df)), 8)
    dups = df.iloc[dup_idx].copy()
    df = pd.concat([df, dups], ignore_index=True)

    return df.sample(frac=1, random_state=42).reset_index(drop=True)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    for campus, cid in CAMPUSES.items():
        print(f"\n[Generating] {campus} Campus ({cid})")
        stub = campus.lower()

        students = generate_students(campus, cid, n=80)
        courses  = generate_courses(campus, cid)
        sids     = students["Student_ID"].unique().tolist()
        assessments = generate_assessments(campus, cid, sids)

        students.to_csv(os.path.join(OUT_DIR, f"students_{stub}.csv"), index=False)
        courses.to_csv( os.path.join(OUT_DIR, f"courses_{stub}.csv"),  index=False)
        assessments.to_csv(os.path.join(OUT_DIR, f"assessments_{stub}.csv"), index=False)

        print(f"  students_{stub}.csv       → {len(students)} rows")
        print(f"  courses_{stub}.csv        → {len(courses)} rows")
        print(f"  assessments_{stub}.csv    → {len(assessments)} rows")

    print("\n✅ Raw data generation complete.")