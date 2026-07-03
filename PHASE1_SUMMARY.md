# PHASE 1: DATA COLLECTION & LOADING - SUMMARY REPORT

**Project**: Multi-Campus Education Data Preprocessing Pipeline  
**Date**: February 10, 2026  
**Phase**: 1 of 6  

---

## 1. OBJECTIVES ✓

- [x] Create 3-campus datasets (CSV/Excel) with intentional data issues
- [x] Load all datasets using pandas
- [x] Add metadata: Source_Campus_File, Campus_ID, Campus_Name, Upload_Date
- [x] Generate data profiling summary (shape, types, missing counts)

---

## 2. DELIVERABLES COMPLETED

### 2.1 Raw Data Files Created

**Directory**: `raw_data/`

#### Huye Campus (CSV Format)
- `huye_students.csv` - 159 records (150 + 6% duplicates)
- `huye_courses.csv` - 420 records (400 + 5% duplicates)
- `huye_assessments.csv` - 535 records (500 + 7% duplicates)

#### Kigali Campus (Excel Format)
- `kigali_students.xlsx` - 210 records (200 + 5% duplicates)
- `kigali_courses.xlsx` - 477 records (450 + 6% duplicates)
- `kigali_results.xlsx` - 594 records (550 + 8% duplicates)

#### Musanze Campus (CSV Format)
- `musanze_students.csv` - 128 records (120 + 7% duplicates)
- `musanze_enrollments.csv` - 315 records (300 + 5% duplicates)
- `musanze_marks.csv` - 414 records (380 + 9% duplicates)

**Total Records**: 3,252 across 9 files

### 2.2 Jupyter Notebook
- `01_load_and_profile.ipynb` - Complete loading and profiling analysis

---

## 3. DATA PROFILE SUMMARY

### 3.1 Overall Statistics

| Campus  | Students | Course Records | Assessment Records |
|---------|----------|----------------|-------------------|
| Huye    | 159      | 420            | 535               |
| Kigali  | 210      | 477            | 594               |
| Musanze | 128      | 315            | 414               |
| **TOTAL** | **497** | **1,212**     | **1,543**         |

### 3.2 File Formats
- **Huye**: CSV files (3 files)
- **Kigali**: Excel files (3 files)
- **Musanze**: CSV files (3 files)

### 3.3 Metadata Fields Added
All datasets now include:
- `Campus_ID`: Campus identifier (HUY/KGL/MUS)
- `Campus_Name`: Full campus name
- `Source_Campus_File`: Original filename
- `Upload_Date`: Date of data loading

---

## 4. DATA QUALITY ISSUES IDENTIFIED

### 4.1 Missing Values

**Student Data:**
- Phone numbers: 15-25% missing across campuses
- Gender: 10-20% missing
- Date of birth: Some missing values

**Course Data:**
- Course codes: 3-5% missing
- Module codes: 3-4% missing

**Assessment Data:**
- Marks/Scores: 3-5% missing
- Attendance rates: 5-7% missing

### 4.2 Duplicate Records

| Dataset Type | Huye | Kigali | Musanze |
|--------------|------|--------|---------|
| Students     | 6%   | 5%     | 7%      |
| Courses      | 5%   | 6%     | 5%      |
| Assessments  | 7%   | 8%     | 9%      |

### 4.3 Outliers Detected

**Marks/Scores:**
- Values > 100 (max observed: 999)
- Negative values (min observed: -20)
- Unrealistic scores (150, 200)

**Credits/Units:**
- Negative credits (-2)
- Zero units (0)

### 4.4 Inconsistent Formats

**Date Formats:**
- Huye: YYYY-MM-DD and DD/MM/YYYY
- Kigali: DD-MM-YYYY
- Musanze: YYYY/MM/DD and DD.MM.YYYY

**Course Codes:**
- CS101 vs CS 101 vs CS-101
- IT201 vs IT 201 vs IT-201

**Program Names:**
- Computer Science vs computer science vs COMPUTER SCIENCE
- Software Engineering vs Software engineering vs Software Eng

**Level/Year Encoding:**
- Numbers: 1, 2, 3, 4
- Strings: L1, L2, L3, L4
- Mixed formats

**Semester:**
- Numbers: 1, 2
- Strings: S1, S2

### 4.5 Noisy Data

**Whitespace Issues:**
- Leading spaces in names
- Trailing spaces in codes
- Multiple spaces between words

**Special Characters:**
- @ symbols in names
- # symbols in course names
- Inconsistent hyphenation

**Inconsistent Casing:**
- All caps: JOHN DOE
- Mixed case: John Doe
- Lower case: john doe

### 4.6 Schema Inconsistencies

**Student ID Fields:**
- Huye: `Student_ID`
- Kigali: `StudentID`
- Musanze: `ID`

**Name Fields:**
- Huye: `First_Name` + `Last_Name`
- Kigali: `FullName`
- Musanze: `Name`

**Gender Fields:**
- Huye: `Gender`
- Kigali: `Sex`
- Musanze: `Gender`

**Date of Birth Fields:**
- Huye: `DOB`
- Kigali: `DateOfBirth`
- Musanze: `Birth_Date`

---

## 5. KEY OBSERVATIONS

### 5.1 Data Diversity
✓ Successfully created realistic multi-campus scenario  
✓ Different file formats (CSV, Excel) mimic real-world integration challenges  
✓ Schema variations reflect typical institutional data silos

### 5.2 Data Quality Challenges
✓ All required data quality issues present:
  - Missing values ✓
  - Duplicates ✓
  - Outliers ✓
  - Inconsistent formats ✓
  - Noisy data ✓

### 5.3 Realistic Complexity
✓ Datasets large enough for meaningful analysis (497 students)  
✓ Multiple assessment types (CAT, Exam, Assignment, Project)  
✓ Multi-year data (2021-2025 intakes)  
✓ Multiple academic years and semesters

---

## 6. NEXT STEPS (Phase 2)

### Data Cleaning Tasks

**Priority 1: Missing Data**
- Analyze missing patterns
- Decide imputation strategies (mean/median/mode)
- Implement filling or dropping strategies

**Priority 2: Duplicates**
- Identify duplicate criteria (Student_ID, composite keys)
- Implement de-duplication policy
- Document removed records

**Priority 3: Outliers**
- Apply IQR or Z-score methods
- Cap, remove, or set to NaN
- Validate mark ranges (0-100)

**Priority 4: Format Standardization**
- Standardize all dates to YYYY-MM-DD
- Normalize text fields (casing, trimming)
- Unify course codes (remove spaces/hyphens)

**Priority 5: Data Cleaning**
- Remove special characters
- Trim whitespace
- Validate numeric constraints

---

## 7. TECHNICAL NOTES

### Libraries Used
- pandas 2.x
- numpy
- matplotlib
- seaborn
- openpyxl (for Excel files)

### Data Storage
- All raw data preserved in `raw_data/` directory
- No modifications to original files
- Metadata added during loading (non-destructive)

### Reproducibility
- Random seed set to 42
- Deterministic data generation
- All transformations documented in notebook

---

## 8. CONCLUSION

✅ **Phase 1 Successfully Completed**

All objectives met:
- 3 campuses with 3 datasets each (9 total files)
- Intentional data quality issues introduced
- All data loaded and profiled
- Metadata added to all datasets
- Comprehensive profiling summary generated
- Ready for Phase 2 (Data Cleaning)

**Status**: READY FOR PHASE 2 - DATA CLEANING

---

*Report generated: February 10, 2026*
