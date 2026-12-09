"""
build_data_dictionary.py
------------------------
Generates documentation/data_dictionary.xlsx containing a complete, formatted
data dictionary and primary/foreign key relationship reference for all tables.
"""

from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = PROJECT_ROOT / "documentation" / "data_dictionary.xlsx"

HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
ALT_FILL = PatternFill(start_color="F7F9FC", end_color="F7F9FC", fill_type="solid")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
BOLD_FONT = Font(name="Calibri", size=10, bold=True, color="1F2937")
BODY_FONT = Font(name="Calibri", size=10, color="1F2937")
THIN_BORDER = Border(
    left=Side(style="thin", color="D1D5DB"),
    right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"),
    bottom=Side(style="thin", color="D1D5DB"),
)


def style_sheet_table(ws, start_row: int, end_row: int, num_cols: int, col_widths: list[int]) -> None:
    """Apply clean header styling, zebra striping, borders, and column widths."""
    for c in range(1, num_cols + 1):
        cell = ws.cell(row=start_row, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
        ws.column_dimensions[get_column_letter(c)].width = col_widths[c - 1]
    ws.row_dimensions[start_row].height = 26

    for r in range(start_row + 1, end_row + 1):
        ws.row_dimensions[r].height = 24
        for c in range(1, num_cols + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if (r - start_row) % 2 == 0:
                cell.fill = ALT_FILL


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    # Sheet 1: Data Dictionary
    ws1 = wb.active
    ws1.title = "Data Dictionary"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "DATA DICTIONARY — STUDENT PERFORMANCE AND ATTENDANCE DASHBOARD"
    ws1["A1"].font = Font(name="Calibri", size=14, bold=True, color="1F4E78")
    ws1["A2"] = "Covers normalized operational tables (Students, Subjects, Marks, Attendance) and Power BI DimDate."
    ws1["A2"].font = Font(name="Calibri", size=10, italic=True, color="4B5563")

    headers = [
        "Table Name", "Column Name", "Data Type", "Key Type",
        "Nullable", "Description", "Example", "Validation Rule"
    ]
    ws1.append([])
    ws1.append(headers)

    rows = [
        # Students
        ("Students", "student_id", "VARCHAR(10)", "PK", "No", "Unique identifier assigned to each student", "STU001", "Non-null, unique, matches STU[0-9]{3}"),
        ("Students", "student_name", "VARCHAR(100)", "None", "No", "Full standardized name of the student", "Aarav Sharma", "Non-null, trimmed Title Case string"),
        ("Students", "class", "VARCHAR(50)", "None", "No", "Academic program / branch enrolled in", "B.Tech CSE", "Must be in {B.Tech CSE, B.Tech Data Science, B.Tech AI & ML}"),
        ("Students", "section", "CHAR(1)", "None", "No", "Class section code", "A", "Must be in {A, B, C}, uppercase"),
        ("Students", "semester", "VARCHAR(10)", "None", "No", "Current academic semester", "Sem 3", "Must be in {Sem 3, Sem 4}"),
        ("Students", "enrollment_date", "DATE", "None", "No", "Date the student enrolled in the semester", "2025-07-12", "Valid ISO date YYYY-MM-DD"),
        # Subjects
        ("Subjects", "subject_id", "VARCHAR(10)", "PK", "No", "Unique identifier for each subject", "SUB101", "Non-null, unique, matches SUB[0-9]{3}"),
        ("Subjects", "subject_name", "VARCHAR(100)", "None", "No", "Official course title", "Data Structures & Algorithms", "Non-null descriptive text"),
        ("Subjects", "subject_code", "VARCHAR(15)", "Unique", "No", "University syllabus course code", "CS201", "Non-null, unique uppercase alphanumeric code"),
        ("Subjects", "maximum_marks", "INTEGER", "None", "No", "Maximum achievable exam marks", "100", "Integer > 0 (100)"),
        ("Subjects", "passing_marks", "INTEGER", "None", "No", "Minimum marks required to pass (40%)", "40", "0 < passing_marks <= maximum_marks"),
        # Marks
        ("Marks", "marks_id", "VARCHAR(12)", "PK", "No", "Unique identifier for each exam mark record", "MRK0001", "Non-null, unique, matches MRK[0-9]{4}"),
        ("Marks", "student_id", "VARCHAR(10)", "FK -> Students", "No", "Student receiving the mark", "STU001", "Must exist in Students.student_id"),
        ("Marks", "subject_id", "VARCHAR(10)", "FK -> Subjects", "No", "Subject examined", "SUB101", "Must exist in Subjects.subject_id"),
        ("Marks", "exam_type", "VARCHAR(20)", "None", "No", "Examination category", "Mid-Term", "Must be Mid-Term or End-Term"),
        ("Marks", "marks_obtained", "INTEGER", "None", "No", "Marks scored by the student", "78", "0 <= marks_obtained <= maximum_marks"),
        ("Marks", "maximum_marks", "INTEGER", "None", "No", "Maximum marks for the exam", "100", "Integer > 0"),
        ("Marks", "exam_date", "DATE", "FK -> DimDate (BI)", "No", "Date on which the exam took place", "2025-10-10", "Valid ISO date YYYY-MM-DD"),
        # Attendance
        ("Attendance", "attendance_id", "VARCHAR(12)", "PK", "No", "Unique identifier for each attendance summary record", "ATT0001", "Non-null, unique, matches ATT[0-9]{4}"),
        ("Attendance", "student_id", "VARCHAR(10)", "FK -> Students", "No", "Student whose attendance is recorded", "STU001", "Must exist in Students.student_id"),
        ("Attendance", "subject_id", "VARCHAR(10)", "FK -> Subjects", "No", "Subject for which classes were held", "SUB101", "Must exist in Subjects.subject_id"),
        ("Attendance", "total_classes", "INTEGER", "None", "No", "Total classes conducted in the period", "28", "Integer > 0"),
        ("Attendance", "attended_classes", "INTEGER", "None", "No", "Number of classes attended by the student", "24", "0 <= attended_classes <= total_classes"),
        ("Attendance", "attendance_date", "DATE", "FK -> DimDate (BI)", "No", "Checkpoint date of the attendance period", "2025-09-18", "Valid ISO date YYYY-MM-DD"),
        # DimDate (Power BI)
        ("DimDate", "Date", "DATE", "PK (Date Table)", "No", "Calendar date key for Power BI time intelligence", "2025-10-10", "Continuous daily calendar 2025-07-01 to 2026-06-30"),
        ("DimDate", "Year", "INTEGER", "None", "No", "Calendar year", "2025", "4-digit integer"),
        ("DimDate", "MonthNumber", "INTEGER", "None", "No", "Month number (1-12)", "10", "1 <= MonthNumber <= 12"),
        ("DimDate", "MonthName", "VARCHAR(15)", "None", "No", "Month name sorted by MonthNumber", "October", "Valid English month name"),
        ("DimDate", "Quarter", "VARCHAR(6)", "None", "No", "Calendar quarter label", "Q4", "Q1..Q4"),
    ]

    for row in rows:
        ws1.append(list(row))

    style_sheet_table(
        ws1, start_row=4, end_row=4 + len(rows), num_cols=8,
        col_widths=[14, 18, 14, 18, 10, 42, 26, 44]
    )
    ws1.freeze_panes = "A5"

    # Sheet 2: Keys & Relationships
    ws2 = wb.create_sheet("Keys & Relationships")
    ws2["A1"] = "PRIMARY KEYS, FOREIGN KEYS & STAR SCHEMA RELATIONSHIPS"
    ws2["A1"].font = Font(name="Calibri", size=14, bold=True, color="1F4E78")
    ws2["A2"] = "Explains entity integrity and analytical relationships across SQL and Power BI."
    ws2["A2"].font = Font(name="Calibri", size=10, italic=True, color="4B5563")

    rel_headers = ["Relationship / Key", "Parent Table (1)", "Child Table (*)", "Key Column(s)", "Cardinality", "Purpose"]
    ws2.append([])
    ws2.append(rel_headers)

    rel_rows = [
        ("Primary Key", "Students", "—", "student_id", "Unique (1)", "Uniquely identifies each enrolled student."),
        ("Primary Key", "Subjects", "—", "subject_id", "Unique (1)", "Uniquely identifies each academic subject."),
        ("Primary Key", "Marks", "—", "marks_id", "Unique (1)", "Uniquely identifies each exam score entry."),
        ("Primary Key", "Attendance", "—", "attendance_id", "Unique (1)", "Uniquely identifies each attendance period entry."),
        ("Foreign Key", "Students", "Marks", "student_id", "1 : Many", "Links every exam score to a valid student."),
        ("Foreign Key", "Subjects", "Marks", "subject_id", "1 : Many", "Links every exam score to a valid subject."),
        ("Foreign Key", "Students", "Attendance", "student_id", "1 : Many", "Links every attendance log to a valid student."),
        ("Foreign Key", "Subjects", "Attendance", "subject_id", "1 : Many", "Links every attendance log to a valid subject."),
        ("Power BI Date Link", "DimDate", "Marks", "Date -> exam_date", "1 : Many (Active)", "Enables exam date filtering and time intelligence."),
        ("Power BI Date Link", "DimDate", "Attendance", "Date -> attendance_date", "1 : Many (Active)", "Enables attendance period filtering across months."),
    ]
    for r in rel_rows:
        ws2.append(list(r))

    style_sheet_table(
        ws2, start_row=4, end_row=4 + len(rel_rows), num_cols=6,
        col_widths=[20, 18, 18, 24, 18, 52]
    )
    ws2.freeze_panes = "A5"

    wb.save(OUT_PATH)
    print(f"Data dictionary saved to: {OUT_PATH}")


if __name__ == "__main__":
    main()
