"""
generate_dataset.py
-------------------
Generates realistic synthetic academic datasets for the Student Performance and
Attendance Dashboard project using a fixed random seed for reproducibility.

Outputs (saved in data/raw/):
- students.csv
- subjects.csv
- marks.csv
- attendance.csv
- verification_20_students.csv (20-student manual verification dataset)

Controlled data-quality defects are intentionally injected into the main raw
CSV files so that data_cleaning.py can detect, fix/standardize, or reject them.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharv", "Advik", "Pranav", "Rohan",
    "Ananya", "Diya", "Saanvi", "Aadhya", "Kiara", "Myra", "Pari", "Anika",
    "Navya", "Riya", "Kavya", "Ira", "Meera", "Sneha", "Pooja",
    "Nikhil", "Siddharth", "Karan", "Rahul", "Varun", "Tanya", "Neha", "Shreya",
    "Priya", "Ritika", "Harsh", "Yash", "Dev", "Manav", "Gaurav", "Nandini",
    "Simran", "Aditi", "Kriti", "Muskan"
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Reddy", "Nair",
    "Iyer", "Joshi", "Mehta", "Malhotra", "Agarwal", "Rao", "Das", "Bose",
    "Chauhan", "Yadav", "Pandey", "Mishra", "Tiwari", "Saxena", "Bhat", "Kulkarni",
    "Deshmukh", "Jain", "Kapoor", "Bansal", "Chopra", "Sinha"
]


def generate_subjects() -> pd.DataFrame:
    """Create the 6 core B.Tech subjects catalog."""
    subjects = [
        ("SUB101", "Data Structures & Algorithms", "CS201", 100, 40),
        ("SUB102", "Database Management Systems", "CS202", 100, 40),
        ("SUB103", "Python for Data Science", "DA201", 100, 40),
        ("SUB104", "Probability & Statistics", "MA201", 100, 40),
        ("SUB105", "Computer Networks", "CS203", 100, 40),
        ("SUB106", "Discrete Mathematics", "MA202", 100, 40),
    ]
    df = pd.DataFrame(
        subjects,
        columns=["subject_id", "subject_name", "subject_code", "maximum_marks", "passing_marks"],
    )
    return df


def generate_students(rng: np.random.Generator, num_students: int = 250) -> tuple[pd.DataFrame, np.ndarray]:
    """Generate clean student master rows plus latent academic ability scores."""
    classes = ["B.Tech CSE", "B.Tech Data Science", "B.Tech AI & ML"]
    sections = ["A", "B", "C"]
    semesters = ["Sem 3", "Sem 4"]

    rows = []
    abilities = rng.normal(loc=0.0, scale=1.0, size=num_students)

    for i in range(1, num_students + 1):
        student_id = f"STU{i:03d}"
        name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        cls = rng.choice(classes, p=[0.40, 0.35, 0.25])
        sec = rng.choice(sections)
        sem = rng.choice(semesters, p=[0.50, 0.50])
        if sem == "Sem 3":
            enroll_day = int(rng.integers(1, 29))
            enroll_date = f"2025-07-{enroll_day:02d}"
        else:
            enroll_day = int(rng.integers(1, 29))
            enroll_date = f"2026-01-{enroll_day:02d}"

        rows.append({
            "student_id": student_id,
            "student_name": name,
            "class": cls,
            "section": sec,
            "semester": sem,
            "enrollment_date": enroll_date,
        })

    return pd.DataFrame(rows), abilities


def generate_marks_and_attendance(
    rng: np.random.Generator,
    students_df: pd.DataFrame,
    subjects_df: pd.DataFrame,
    abilities: np.ndarray,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate correlated marks and attendance records across exams and subjects."""
    # Subject difficulty adjustments so some subjects clearly have lower averages
    subject_difficulty = {
        "SUB101": 0.0,
        "SUB102": 3.0,
        "SUB103": 5.0,
        "SUB104": -9.5,  # Probability & Statistics (hardest)
        "SUB105": 1.5,
        "SUB106": -7.0,  # Discrete Mathematics (second hardest)
    }

    marks_rows = []
    att_rows = []
    m_counter = 1
    a_counter = 1

    for idx, stu in students_df.iterrows():
        stu_id = stu["student_id"]
        sem = stu["semester"]
        ability = abilities[idx]

        # Base attendance propensity (some students deliberately fall below 75%)
        if idx % 11 == 0:
            # High-risk struggling cohort (~9%): low attendance and lower preparation
            base_att_rate = float(rng.uniform(0.38, 0.66))
            ability = float(rng.uniform(-2.6, -1.3))
        elif idx % 5 == 0:
            # Moderate attendance shortage cohort (~18%)
            base_att_rate = float(rng.uniform(0.55, 0.74))
        else:
            base_att_rate = float(np.clip(0.84 + 0.08 * ability + rng.normal(0, 0.06), 0.55, 0.99))

        for _, sub in subjects_df.iterrows():
            sub_id = sub["subject_id"]
            max_marks = int(sub["maximum_marks"])
            diff = subject_difficulty[sub_id]

            # Attendance across two checkpoints (Mid-Term period & End-Term period)
            if sem == "Sem 3":
                att_dates = ["2025-09-18", "2025-11-20"]
                exam_dates = {"Mid-Term": "2025-10-10", "End-Term": "2025-12-12"}
            else:
                att_dates = ["2026-02-18", "2026-04-22"]
                exam_dates = {"Mid-Term": "2026-03-10", "End-Term": "2026-05-15"}

            total_att_rate_for_sub = []
            for a_date in att_dates:
                total_classes = int(rng.integers(24, 33))
                sub_att_rate = float(np.clip(base_att_rate + rng.normal(0, 0.05), 0.35, 1.0))
                attended = int(round(total_classes * sub_att_rate))
                attended = max(0, min(attended, total_classes))
                total_att_rate_for_sub.append(attended / total_classes)

                att_rows.append({
                    "attendance_id": f"ATT{a_counter:04d}",
                    "student_id": stu_id,
                    "subject_id": sub_id,
                    "total_classes": total_classes,
                    "attended_classes": attended,
                    "attendance_date": a_date,
                })
                a_counter += 1

            avg_sub_att = float(np.mean(total_att_rate_for_sub))

            # Marks positively correlated with attendance and student ability
            for exam_type, ex_date in exam_dates.items():
                exam_shift = -3.0 if exam_type == "Mid-Term" else 2.5
                raw_score = (
                    32.0
                    + 42.0 * avg_sub_att
                    + 11.5 * ability
                    + diff
                    + exam_shift
                    + rng.normal(0, 6.5)
                )
                marks_obtained = int(np.clip(round(raw_score), 12, max_marks))

                marks_rows.append({
                    "marks_id": f"MRK{m_counter:04d}",
                    "student_id": stu_id,
                    "subject_id": sub_id,
                    "exam_type": exam_type,
                    "marks_obtained": marks_obtained,
                    "maximum_marks": max_marks,
                    "exam_date": ex_date,
                })
                m_counter += 1

    return pd.DataFrame(marks_rows), pd.DataFrame(att_rows)


def inject_data_quality_issues(
    rng: np.random.Generator,
    students_df: pd.DataFrame,
    subjects_df: pd.DataFrame,
    marks_df: pd.DataFrame,
    att_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Inject controlled, realistic data quality defects into raw tables."""
    stu_raw = students_df.copy()
    sub_raw = subjects_df.copy()
    mrk_raw = marks_df.copy()
    att_raw = att_df.copy()

    # 1. Inconsistent text formatting (valid records after standardization)
    for i in [2, 14, 27, 45, 78, 110, 155, 198, 220]:
        stu_raw.loc[i, "student_name"] = f"  {stu_raw.loc[i, 'student_name'].lower()}  "
        stu_raw.loc[i, "class"] = stu_raw.loc[i, "class"].lower()
        stu_raw.loc[i, "section"] = f" {stu_raw.loc[i, 'section'].lower()} "
        stu_raw.loc[i, "semester"] = stu_raw.loc[i, "semester"].upper()

    for i in [5, 25, 60, 120, 240, 500, 900, 1500]:
        mrk_raw.loc[i, "exam_type"] = "  mid-term " if mrk_raw.loc[i, "exam_type"] == "Mid-Term" else "END-TERM  "

    # 2. Missing values in extra corrupted student rows & duplicates
    corrupted_students = pd.DataFrame([
        {"student_id": "STU251", "student_name": np.nan, "class": "B.Tech CSE", "section": "A", "semester": "Sem 3", "enrollment_date": "2025-07-10"},
        {"student_id": "STU252", "student_name": "Karan Mehta", "class": np.nan, "section": "B", "semester": "Sem 4", "enrollment_date": "2026-01-12"},
        {"student_id": "STU253", "student_name": "Riya Das", "class": "B.Tech AI & ML", "section": "C", "semester": "Sem 3", "enrollment_date": "invalid-date"},
    ])
    dup_students = stu_raw.iloc[[0, 10, 25, 50, 100]].copy()
    stu_raw = pd.concat([stu_raw, corrupted_students, dup_students], ignore_index=True)

    # 3. Marks defects: duplicates, missing values, negative marks, >max_marks, invalid FK, bad dates
    dup_marks = mrk_raw.iloc[[0, 15, 30, 45, 60, 75, 90, 105, 120, 135]].copy()

    bad_marks = pd.DataFrame([
        # Negative marks (4)
        {"marks_id": "MRK9001", "student_id": "STU005", "subject_id": "SUB101", "exam_type": "Mid-Term", "marks_obtained": -12, "maximum_marks": 100, "exam_date": "2025-10-10"},
        {"marks_id": "MRK9002", "student_id": "STU018", "subject_id": "SUB104", "exam_type": "End-Term", "marks_obtained": -5, "maximum_marks": 100, "exam_date": "2025-12-12"},
        {"marks_id": "MRK9003", "student_id": "STU042", "subject_id": "SUB102", "exam_type": "Mid-Term", "marks_obtained": -1, "maximum_marks": 100, "exam_date": "2026-03-10"},
        {"marks_id": "MRK9004", "student_id": "STU077", "subject_id": "SUB106", "exam_type": "End-Term", "marks_obtained": -20, "maximum_marks": 100, "exam_date": "2026-05-15"},
        # Marks > maximum_marks (4)
        {"marks_id": "MRK9005", "student_id": "STU011", "subject_id": "SUB103", "exam_type": "Mid-Term", "marks_obtained": 108, "maximum_marks": 100, "exam_date": "2025-10-10"},
        {"marks_id": "MRK9006", "student_id": "STU033", "subject_id": "SUB105", "exam_type": "End-Term", "marks_obtained": 115, "maximum_marks": 100, "exam_date": "2025-12-12"},
        {"marks_id": "MRK9007", "student_id": "STU089", "subject_id": "SUB101", "exam_type": "Mid-Term", "marks_obtained": 102, "maximum_marks": 100, "exam_date": "2026-03-10"},
        {"marks_id": "MRK9008", "student_id": "STU120", "subject_id": "SUB102", "exam_type": "End-Term", "marks_obtained": 125, "maximum_marks": 100, "exam_date": "2026-05-15"},
        # Missing marks_obtained / exam_date (5)
        {"marks_id": "MRK9009", "student_id": "STU014", "subject_id": "SUB101", "exam_type": "Mid-Term", "marks_obtained": np.nan, "maximum_marks": 100, "exam_date": "2025-10-10"},
        {"marks_id": "MRK9010", "student_id": "STU055", "subject_id": "SUB104", "exam_type": "End-Term", "marks_obtained": np.nan, "maximum_marks": 100, "exam_date": "2025-12-12"},
        {"marks_id": "MRK9011", "student_id": "STU099", "subject_id": "SUB103", "exam_type": "Mid-Term", "marks_obtained": 72, "maximum_marks": 100, "exam_date": np.nan},
        {"marks_id": "MRK9012", "student_id": "STU144", "subject_id": "SUB105", "exam_type": "End-Term", "marks_obtained": np.nan, "maximum_marks": 100, "exam_date": "2026-05-15"},
        {"marks_id": "MRK9013", "student_id": "STU201", "subject_id": "SUB106", "exam_type": "Mid-Term", "marks_obtained": 66, "maximum_marks": 100, "exam_date": "2025-13-45"},
        # Invalid foreign keys (5)
        {"marks_id": "MRK9014", "student_id": "STU999", "subject_id": "SUB101", "exam_type": "Mid-Term", "marks_obtained": 74, "maximum_marks": 100, "exam_date": "2025-10-10"},
        {"marks_id": "MRK9015", "student_id": "STU888", "subject_id": "SUB102", "exam_type": "End-Term", "marks_obtained": 81, "maximum_marks": 100, "exam_date": "2025-12-12"},
        {"marks_id": "MRK9016", "student_id": "STU022", "subject_id": "SUB999", "exam_type": "Mid-Term", "marks_obtained": 69, "maximum_marks": 100, "exam_date": "2026-03-10"},
        {"marks_id": "MRK9017", "student_id": "STU251", "subject_id": "SUB103", "exam_type": "Mid-Term", "marks_obtained": 77, "maximum_marks": 100, "exam_date": "2025-10-10"},
        {"marks_id": "MRK9018", "student_id": "STU064", "subject_id": "SUB777", "exam_type": "End-Term", "marks_obtained": 58, "maximum_marks": 100, "exam_date": "2026-05-15"},
    ])
    mrk_raw = pd.concat([mrk_raw, dup_marks, bad_marks], ignore_index=True)

    # 4. Attendance defects: duplicates, negative attendance, attended > total, missing, invalid FK, bad dates
    dup_att = att_raw.iloc[[2, 18, 40, 72, 110, 150, 210, 300]].copy()
    bad_att = pd.DataFrame([
        # Negative attendance / zero total (4)
        {"attendance_id": "ATT9001", "student_id": "STU007", "subject_id": "SUB101", "total_classes": 30, "attended_classes": -4, "attendance_date": "2025-09-18"},
        {"attendance_id": "ATT9002", "student_id": "STU031", "subject_id": "SUB104", "total_classes": 28, "attended_classes": -2, "attendance_date": "2025-11-20"},
        {"attendance_id": "ATT9003", "student_id": "STU062", "subject_id": "SUB102", "total_classes": 0, "attended_classes": 0, "attendance_date": "2026-02-18"},
        {"attendance_id": "ATT9004", "student_id": "STU105", "subject_id": "SUB105", "total_classes": -10, "attended_classes": 5, "attendance_date": "2026-04-22"},
        # Attended > total_classes (5)
        {"attendance_id": "ATT9005", "student_id": "STU012", "subject_id": "SUB101", "total_classes": 25, "attended_classes": 29, "attendance_date": "2025-09-18"},
        {"attendance_id": "ATT9006", "student_id": "STU048", "subject_id": "SUB103", "total_classes": 26, "attended_classes": 31, "attendance_date": "2025-11-20"},
        {"attendance_id": "ATT9007", "student_id": "STU093", "subject_id": "SUB106", "total_classes": 30, "attended_classes": 35, "attendance_date": "2026-02-18"},
        {"attendance_id": "ATT9008", "student_id": "STU137", "subject_id": "SUB102", "total_classes": 28, "attended_classes": 30, "attendance_date": "2026-04-22"},
        {"attendance_id": "ATT9009", "student_id": "STU176", "subject_id": "SUB104", "total_classes": 24, "attended_classes": 27, "attendance_date": "2025-09-18"},
        # Missing values & bad dates (4)
        {"attendance_id": "ATT9010", "student_id": "STU019", "subject_id": "SUB103", "total_classes": 28, "attended_classes": np.nan, "attendance_date": "2025-09-18"},
        {"attendance_id": "ATT9011", "student_id": "STU084", "subject_id": "SUB105", "total_classes": np.nan, "attended_classes": 22, "attendance_date": "2026-02-18"},
        {"attendance_id": "ATT9012", "student_id": "STU152", "subject_id": "SUB101", "total_classes": 29, "attended_classes": 24, "attendance_date": np.nan},
        {"attendance_id": "ATT9013", "student_id": "STU215", "subject_id": "SUB106", "total_classes": 27, "attended_classes": 21, "attendance_date": "2026-99-99"},
        # Invalid foreign keys (4)
        {"attendance_id": "ATT9014", "student_id": "STU999", "subject_id": "SUB101", "total_classes": 30, "attended_classes": 25, "attendance_date": "2025-09-18"},
        {"attendance_id": "ATT9015", "student_id": "STU040", "subject_id": "SUB999", "total_classes": 28, "attended_classes": 20, "attendance_date": "2025-11-20"},
        {"attendance_id": "ATT9016", "student_id": "STU251", "subject_id": "SUB102", "total_classes": 26, "attended_classes": 19, "attendance_date": "2026-02-18"},
        {"attendance_id": "ATT9017", "student_id": "STU777", "subject_id": "SUB104", "total_classes": 25, "attended_classes": 18, "attendance_date": "2026-04-22"},
    ])
    att_raw = pd.concat([att_raw, dup_att, bad_att], ignore_index=True)

    # Shuffle slightly while remaining deterministic via seed
    mrk_raw = mrk_raw.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    att_raw = att_raw.sample(frac=1.0, random_state=SEED).reset_index(drop=True)

    return stu_raw, sub_raw, mrk_raw, att_raw


def generate_verification_dataset() -> pd.DataFrame:
    """
    Create a deterministic 20-student verification dataset spanning all grade
    boundaries (A, B, C, D, E, F) for Excel, Python, and SQL/PLSQL comparison.
    """
    records = [
        ("VER001", "Aarav Verma", "SUB101", "Data Structures & Algorithms", "End-Term", 96, 100, 29, 30),
        ("VER002", "Ananya Sharma", "SUB102", "Database Management Systems", "End-Term", 90, 100, 28, 30),
        ("VER003", "Rohan Gupta", "SUB103", "Python for Data Science", "End-Term", 89, 100, 27, 30),
        ("VER004", "Diya Patel", "SUB104", "Probability & Statistics", "End-Term", 84, 100, 25, 30),
        ("VER005", "Vivaan Singh", "SUB105", "Computer Networks", "End-Term", 80, 100, 26, 30),
        ("VER006", "Saanvi Reddy", "SUB106", "Discrete Mathematics", "End-Term", 79, 100, 24, 30),
        ("VER007", "Aditya Nair", "SUB101", "Data Structures & Algorithms", "End-Term", 75, 100, 24, 30),
        ("VER008", "Kiara Iyer", "SUB102", "Database Management Systems", "End-Term", 70, 100, 23, 30),
        ("VER009", "Arjun Joshi", "SUB103", "Python for Data Science", "End-Term", 69, 100, 22, 30),
        ("VER010", "Myra Mehta", "SUB104", "Probability & Statistics", "End-Term", 64, 100, 21, 30),
        ("VER011", "Ishaan Malhotra", "SUB105", "Computer Networks", "End-Term", 60, 100, 22, 30),
        ("VER012", "Navya Agarwal", "SUB106", "Discrete Mathematics", "End-Term", 59, 100, 20, 30),
        ("VER013", "Pranav Rao", "SUB101", "Data Structures & Algorithms", "End-Term", 52, 100, 19, 30),
        ("VER014", "Kavya Das", "SUB102", "Database Management Systems", "End-Term", 45, 100, 21, 30),
        ("VER015", "Shaurya Bose", "SUB103", "Python for Data Science", "End-Term", 40, 100, 18, 30),
        ("VER016", "Riya Chauhan", "SUB104", "Probability & Statistics", "End-Term", 39, 100, 17, 30),
        ("VER017", "Yash Yadav", "SUB105", "Computer Networks", "End-Term", 32, 100, 15, 30),
        ("VER018", "Sneha Pandey", "SUB106", "Discrete Mathematics", "End-Term", 24, 100, 14, 30),
        ("VER019", "Karan Tiwari", "SUB103", "Python for Data Science", "End-Term", 100, 100, 30, 30),
        ("VER020", "Pooja Mishra", "SUB104", "Probability & Statistics", "End-Term", 0, 100, 12, 30),
    ]
    return pd.DataFrame(
        records,
        columns=[
            "student_id", "student_name", "subject_id", "subject_name",
            "exam_type", "marks_obtained", "maximum_marks",
            "attended_classes", "total_classes",
        ],
    )


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    subjects_df = generate_subjects()
    students_df, abilities = generate_students(rng, num_students=250)
    marks_df, att_df = generate_marks_and_attendance(rng, students_df, subjects_df, abilities)

    stu_raw, sub_raw, mrk_raw, att_raw = inject_data_quality_issues(
        rng, students_df, subjects_df, marks_df, att_df
    )
    ver_df = generate_verification_dataset()

    stu_raw.to_csv(RAW_DIR / "students.csv", index=False)
    sub_raw.to_csv(RAW_DIR / "subjects.csv", index=False)
    mrk_raw.to_csv(RAW_DIR / "marks.csv", index=False)
    att_raw.to_csv(RAW_DIR / "attendance.csv", index=False)
    ver_df.to_csv(RAW_DIR / "verification_20_students.csv", index=False)

    print("Synthetic raw datasets generated successfully:")
    print(f"  students.csv               : {len(stu_raw)} rows")
    print(f"  subjects.csv               : {len(sub_raw)} rows")
    print(f"  marks.csv                  : {len(mrk_raw)} rows")
    print(f"  attendance.csv             : {len(att_raw)} rows")
    print(f"  verification_20_students.csv: {len(ver_df)} rows")


if __name__ == "__main__":
    main()
