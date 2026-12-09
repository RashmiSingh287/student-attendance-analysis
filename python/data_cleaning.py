"""
data_cleaning.py
----------------
Cleans raw academic CSV files from data/raw/, preserves all rejected rows in
data/rejected/ with explicit rejection reasons, saves clean datasets in
data/clean/, and writes an audit log to reports/data_quality_log.csv.
"""

from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REJECTED_DIR = PROJECT_ROOT / "data" / "rejected"
REPORTS_DIR = PROJECT_ROOT / "reports"


def standardize_text(val: object, mode: str) -> object:
    """Trim whitespace and normalize casing based on field semantics."""
    if pd.isna(val):
        return val
    text = " ".join(str(val).strip().split())
    if mode == "name":
        return text.title()
    if mode == "class":
        lower = text.lower()
        mapping = {
            "b.tech cse": "B.Tech CSE",
            "b.tech data science": "B.Tech Data Science",
            "b.tech ai & ml": "B.Tech AI & ML",
        }
        return mapping.get(lower, text.title())
    if mode == "section":
        return text.upper()
    if mode == "semester":
        lower = text.lower()
        if lower == "sem 3":
            return "Sem 3"
        if lower == "sem 4":
            return "Sem 4"
        return text.title()
    if mode == "exam_type":
        lower = text.lower()
        if lower == "mid-term":
            return "Mid-Term"
        if lower == "end-term":
            return "End-Term"
        return text.title()
    return text


def clean_students(df_raw: pd.DataFrame, log_entries: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Clean students table and collect rejected rows."""
    df = df_raw.copy()
    rejected_parts: list[pd.DataFrame] = []

    # 1. Text standardization
    std_changed = 0
    for col, mode in [
        ("student_name", "name"),
        ("class", "class"),
        ("section", "section"),
        ("semester", "semester"),
    ]:
        before = df[col].copy()
        df[col] = df[col].apply(lambda x: standardize_text(x, mode))
        std_changed += int(((before != df[col]) & before.notna()).sum())
    df["student_id"] = df["student_id"].astype(str).str.strip().str.upper()

    log_entries.append({
        "issue": "Students: Inconsistent text casing/whitespace",
        "rule_applied": "Trim whitespace and standardize casing for student_name, class, section, semester",
        "rows_affected": std_changed,
    })

    # 2. Duplicate detection on primary key student_id
    dup_mask = df.duplicated(subset=["student_id"], keep="first")
    if dup_mask.any():
        rej = df[dup_mask].copy()
        rej["rejection_reason"] = "Duplicate student_id"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Students: Duplicate student records",
        "rule_applied": "Keep first occurrence per student_id and move duplicates to rejected",
        "rows_affected": int(dup_mask.sum()),
    })
    df = df[~dup_mask].copy()

    # 3. Missing critical values
    req_cols = ["student_id", "student_name", "class", "section", "semester", "enrollment_date"]
    miss_mask = df[req_cols].isna().any(axis=1)
    if miss_mask.any():
        rej = df[miss_mask].copy()
        rej["rejection_reason"] = "Missing required student field"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Students: Missing required values",
        "rule_applied": "Reject rows with NULL in student_id, student_name, class, section, semester, or enrollment_date",
        "rows_affected": int(miss_mask.sum()),
    })
    df = df[~miss_mask].copy()

    # 4. Date validation
    parsed_dates = pd.to_datetime(df["enrollment_date"], format="%Y-%m-%d", errors="coerce")
    bad_date_mask = parsed_dates.isna()
    if bad_date_mask.any():
        rej = df[bad_date_mask].copy()
        rej["rejection_reason"] = "Invalid enrollment_date format"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Students: Invalid enrollment_date",
        "rule_applied": "Parse enrollment_date as YYYY-MM-DD and reject invalid dates",
        "rows_affected": int(bad_date_mask.sum()),
    })
    df = df[~bad_date_mask].copy()
    df["enrollment_date"] = parsed_dates[~bad_date_mask].dt.strftime("%Y-%m-%d")

    df = df.sort_values("student_id").reset_index(drop=True)
    rejected_df = pd.concat(rejected_parts, ignore_index=True) if rejected_parts else pd.DataFrame()
    return df, rejected_df


def clean_subjects(df_raw: pd.DataFrame, log_entries: list[dict]) -> pd.DataFrame:
    """Validate and standardize subjects table."""
    df = df_raw.copy()
    df["subject_id"] = df["subject_id"].astype(str).str.strip().str.upper()
    df["subject_name"] = df["subject_name"].astype(str).str.strip()
    df["subject_code"] = df["subject_code"].astype(str).str.strip().str.upper()
    df["maximum_marks"] = pd.to_numeric(df["maximum_marks"], errors="raise").astype(int)
    df["passing_marks"] = pd.to_numeric(df["passing_marks"], errors="raise").astype(int)

    dup_count = int(df.duplicated(subset=["subject_id"]).sum())
    df = df.drop_duplicates(subset=["subject_id"]).sort_values("subject_id").reset_index(drop=True)
    log_entries.append({
        "issue": "Subjects: Duplicate/formatting check",
        "rule_applied": "Standardize IDs/codes and verify unique subject_id",
        "rows_affected": dup_count,
    })
    return df


def clean_marks(
    df_raw: pd.DataFrame,
    valid_students: set[str],
    valid_subjects: set[str],
    log_entries: list[dict],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Clean marks table and collect rejected rows with reasons."""
    df = df_raw.copy()
    rejected_parts: list[pd.DataFrame] = []

    # 1. Text standardization
    before_exam = df["exam_type"].copy()
    df["exam_type"] = df["exam_type"].apply(lambda x: standardize_text(x, "exam_type"))
    std_changed = int(((before_exam != df["exam_type"]) & before_exam.notna()).sum())
    df["marks_id"] = df["marks_id"].astype(str).str.strip().str.upper()
    df["student_id"] = df["student_id"].astype(str).str.strip().str.upper()
    df["subject_id"] = df["subject_id"].astype(str).str.strip().str.upper()

    log_entries.append({
        "issue": "Marks: Inconsistent exam_type casing/whitespace",
        "rule_applied": "Trim whitespace and normalize exam_type to Mid-Term / End-Term",
        "rows_affected": std_changed,
    })

    # 2. Duplicate detection on marks_id
    dup_mask = df.duplicated(subset=["marks_id"], keep="first")
    if dup_mask.any():
        rej = df[dup_mask].copy()
        rej["rejection_reason"] = "Duplicate marks_id"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Marks: Duplicate records",
        "rule_applied": "Keep first occurrence per marks_id and move duplicates to rejected",
        "rows_affected": int(dup_mask.sum()),
    })
    df = df[~dup_mask].copy()

    # 3. Missing critical values
    req_cols = ["marks_id", "student_id", "subject_id", "exam_type", "marks_obtained", "maximum_marks", "exam_date"]
    miss_mask = df[req_cols].isna().any(axis=1)
    if miss_mask.any():
        rej = df[miss_mask].copy()
        rej["rejection_reason"] = "Missing required marks field"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Marks: Missing values",
        "rule_applied": "Reject rows with NULL in marks_obtained, exam_date, or key columns",
        "rows_affected": int(miss_mask.sum()),
    })
    df = df[~miss_mask].copy()

    # 4. Date validation
    parsed_dates = pd.to_datetime(df["exam_date"], format="%Y-%m-%d", errors="coerce")
    bad_date_mask = parsed_dates.isna()
    if bad_date_mask.any():
        rej = df[bad_date_mask].copy()
        rej["rejection_reason"] = "Invalid exam_date format"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Marks: Invalid exam_date",
        "rule_applied": "Parse exam_date as YYYY-MM-DD and reject invalid dates",
        "rows_affected": int(bad_date_mask.sum()),
    })
    df = df[~bad_date_mask].copy()
    df["exam_date"] = parsed_dates[~bad_date_mask].dt.strftime("%Y-%m-%d")

    # 5. Numeric type & range validation (0 <= marks_obtained <= maximum_marks)
    marks_num = pd.to_numeric(df["marks_obtained"], errors="coerce")
    max_num = pd.to_numeric(df["maximum_marks"], errors="coerce")
    invalid_marks_mask = (
        marks_num.isna()
        | max_num.isna()
        | (max_num <= 0)
        | (marks_num < 0)
        | (marks_num > max_num)
    )
    if invalid_marks_mask.any():
        rej = df[invalid_marks_mask].copy()
        rej["rejection_reason"] = "Invalid marks_obtained (negative, > maximum_marks, or non-numeric)"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Marks: Out-of-range or negative marks",
        "rule_applied": "Enforce 0 <= marks_obtained <= maximum_marks and maximum_marks > 0",
        "rows_affected": int(invalid_marks_mask.sum()),
    })
    df = df[~invalid_marks_mask].copy()
    df["marks_obtained"] = marks_num[~invalid_marks_mask].round().astype(int)
    df["maximum_marks"] = max_num[~invalid_marks_mask].round().astype(int)

    # 6. Foreign key validation
    fk_mask = (~df["student_id"].isin(valid_students)) | (~df["subject_id"].isin(valid_subjects))
    if fk_mask.any():
        rej = df[fk_mask].copy()
        rej["rejection_reason"] = "Invalid foreign key (student_id or subject_id not found)"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Marks: Invalid foreign keys",
        "rule_applied": "Verify student_id in clean students and subject_id in clean subjects",
        "rows_affected": int(fk_mask.sum()),
    })
    df = df[~fk_mask].copy()

    df = df.sort_values("marks_id").reset_index(drop=True)
    rejected_df = pd.concat(rejected_parts, ignore_index=True) if rejected_parts else pd.DataFrame()
    return df, rejected_df


def clean_attendance(
    df_raw: pd.DataFrame,
    valid_students: set[str],
    valid_subjects: set[str],
    log_entries: list[dict],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Clean attendance table and collect rejected rows with reasons."""
    df = df_raw.copy()
    rejected_parts: list[pd.DataFrame] = []

    # 1. Standardize key strings
    df["attendance_id"] = df["attendance_id"].astype(str).str.strip().str.upper()
    df["student_id"] = df["student_id"].astype(str).str.strip().str.upper()
    df["subject_id"] = df["subject_id"].astype(str).str.strip().str.upper()

    # 2. Duplicate detection on attendance_id
    dup_mask = df.duplicated(subset=["attendance_id"], keep="first")
    if dup_mask.any():
        rej = df[dup_mask].copy()
        rej["rejection_reason"] = "Duplicate attendance_id"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Attendance: Duplicate records",
        "rule_applied": "Keep first occurrence per attendance_id and move duplicates to rejected",
        "rows_affected": int(dup_mask.sum()),
    })
    df = df[~dup_mask].copy()

    # 3. Missing critical values
    req_cols = ["attendance_id", "student_id", "subject_id", "total_classes", "attended_classes", "attendance_date"]
    miss_mask = df[req_cols].isna().any(axis=1)
    if miss_mask.any():
        rej = df[miss_mask].copy()
        rej["rejection_reason"] = "Missing required attendance field"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Attendance: Missing values",
        "rule_applied": "Reject rows with NULL in attended_classes, total_classes, attendance_date, or key columns",
        "rows_affected": int(miss_mask.sum()),
    })
    df = df[~miss_mask].copy()

    # 4. Date validation
    parsed_dates = pd.to_datetime(df["attendance_date"], format="%Y-%m-%d", errors="coerce")
    bad_date_mask = parsed_dates.isna()
    if bad_date_mask.any():
        rej = df[bad_date_mask].copy()
        rej["rejection_reason"] = "Invalid attendance_date format"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Attendance: Invalid attendance_date",
        "rule_applied": "Parse attendance_date as YYYY-MM-DD and reject invalid dates",
        "rows_affected": int(bad_date_mask.sum()),
    })
    df = df[~bad_date_mask].copy()
    df["attendance_date"] = parsed_dates[~bad_date_mask].dt.strftime("%Y-%m-%d")

    # 5. Numeric & logical range validation
    tot_num = pd.to_numeric(df["total_classes"], errors="coerce")
    att_num = pd.to_numeric(df["attended_classes"], errors="coerce")

    neg_or_zero_mask = tot_num.isna() | att_num.isna() | (tot_num <= 0) | (att_num < 0)
    if neg_or_zero_mask.any():
        rej = df[neg_or_zero_mask].copy()
        rej["rejection_reason"] = "Negative attendance or non-positive total_classes"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Attendance: Negative attendance or zero/negative total_classes",
        "rule_applied": "Enforce total_classes > 0 and attended_classes >= 0",
        "rows_affected": int(neg_or_zero_mask.sum()),
    })
    df = df[~neg_or_zero_mask].copy()
    tot_num = tot_num[~neg_or_zero_mask]
    att_num = att_num[~neg_or_zero_mask]

    exceed_mask = att_num > tot_num
    if exceed_mask.any():
        rej = df[exceed_mask].copy()
        rej["rejection_reason"] = "attended_classes exceeds total_classes"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Attendance: Attended classes > total classes",
        "rule_applied": "Enforce attended_classes <= total_classes",
        "rows_affected": int(exceed_mask.sum()),
    })
    df = df[~exceed_mask].copy()
    df["total_classes"] = tot_num[~exceed_mask].round().astype(int)
    df["attended_classes"] = att_num[~exceed_mask].round().astype(int)

    # 6. Foreign key validation
    fk_mask = (~df["student_id"].isin(valid_students)) | (~df["subject_id"].isin(valid_subjects))
    if fk_mask.any():
        rej = df[fk_mask].copy()
        rej["rejection_reason"] = "Invalid foreign key (student_id or subject_id not found)"
        rejected_parts.append(rej)
    log_entries.append({
        "issue": "Attendance: Invalid foreign keys",
        "rule_applied": "Verify student_id in clean students and subject_id in clean subjects",
        "rows_affected": int(fk_mask.sum()),
    })
    df = df[~fk_mask].copy()

    df = df.sort_values("attendance_id").reset_index(drop=True)
    rejected_df = pd.concat(rejected_parts, ignore_index=True) if rejected_parts else pd.DataFrame()
    return df, rejected_df


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    log_entries: list[dict] = []

    stu_raw = pd.read_csv(RAW_DIR / "students.csv")
    sub_raw = pd.read_csv(RAW_DIR / "subjects.csv")
    mrk_raw = pd.read_csv(RAW_DIR / "marks.csv")
    att_raw = pd.read_csv(RAW_DIR / "attendance.csv")
    ver_raw = pd.read_csv(RAW_DIR / "verification_20_students.csv")

    stu_clean, stu_rej = clean_students(stu_raw, log_entries)
    sub_clean = clean_subjects(sub_raw, log_entries)

    valid_students = set(stu_clean["student_id"])
    valid_subjects = set(sub_clean["subject_id"])

    mrk_clean, mrk_rej = clean_marks(mrk_raw, valid_students, valid_subjects, log_entries)
    att_clean, att_rej = clean_attendance(att_raw, valid_students, valid_subjects, log_entries)

    # Save cleaned tables
    stu_clean.to_csv(CLEAN_DIR / "students.csv", index=False)
    sub_clean.to_csv(CLEAN_DIR / "subjects.csv", index=False)
    mrk_clean.to_csv(CLEAN_DIR / "marks.csv", index=False)
    att_clean.to_csv(CLEAN_DIR / "attendance.csv", index=False)
    ver_raw.to_csv(CLEAN_DIR / "verification_20_students.csv", index=False)

    # Save rejected tables
    stu_rej.to_csv(REJECTED_DIR / "students_rejected.csv", index=False)
    mrk_rej.to_csv(REJECTED_DIR / "marks_rejected.csv", index=False)
    att_rej.to_csv(REJECTED_DIR / "attendance_rejected.csv", index=False)

    # Save data quality log
    log_df = pd.DataFrame(log_entries, columns=["issue", "rule_applied", "rows_affected"])
    log_df.to_csv(REPORTS_DIR / "data_quality_log.csv", index=False)

    # Verify conservation of records: raw == clean + rejected
    summary = [
        ("students", len(stu_raw), len(stu_clean), len(stu_rej)),
        ("subjects", len(sub_raw), len(sub_clean), 0),
        ("marks", len(mrk_raw), len(mrk_clean), len(mrk_rej)),
        ("attendance", len(att_raw), len(att_clean), len(att_rej)),
    ]
    print("=== Data Cleaning Summary ===")
    print(f"{'Table':<12} {'Raw':>6} {'Clean':>6} {'Rejected':>8} {'Match':>7}")
    for tbl, r_cnt, c_cnt, j_cnt in summary:
        ok = (r_cnt == c_cnt + j_cnt)
        print(f"{tbl:<12} {r_cnt:>6} {c_cnt:>6} {j_cnt:>8} {str(ok):>7}")
        assert ok, f"Record count mismatch in {tbl}!"

    print("\nData Quality Log written to:", REPORTS_DIR / "data_quality_log.csv")
    print(log_df.to_string(index=False))


if __name__ == "__main__":
    main()
