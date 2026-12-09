# Methodology and Technical Implementation

## 1. Data Cleaning Methodology (`python/data_cleaning.py`)
Raw institutional data often suffers from entry errors, duplicates, and broken references. Our cleaning pipeline enforces strict quality gates **without silently dropping records**:

1. **Text Standardization:** Leading/trailing spaces are stripped and casing is normalized for `student_name` (Title Case), `class` (`B.Tech CSE`, `B.Tech Data Science`, `B.Tech AI & ML`), `section` (uppercase), `semester` (`Sem 3`, `Sem 4`), and `exam_type` (`Mid-Term`, `End-Term`).
2. **Duplicate Detection:** Duplicate primary keys (`student_id`, `marks_id`, `attendance_id`) are detected; the first valid record is retained while duplicates are moved to `data/rejected/`.
3. **Missing-Value Handling:** Records missing critical identifiers, scores, attendance counts, or dates are rejected and logged with explicit reasons.
4. **Date Validation:** Dates are parsed strictly as `YYYY-MM-DD`; malformed dates (such as `2025-13-45` or `invalid-date`) are rejected.
5. **Domain & Range Validation:**
   - Marks: `0 <= marks_obtained <= maximum_marks` and `maximum_marks > 0`.
   - Attendance: `total_classes > 0` and `0 <= attended_classes <= total_classes`.
6. **Foreign Key Validation:** Marks and attendance rows referencing non-existent `student_id` or `subject_id` keys are rejected.
7. **Audit Reconciliation:** For every table, `Raw Count = Clean Count + Rejected Count` is asserted programmatically (`students: 258 = 250 + 8`, `marks: 3028 = 3000 + 28`, `attendance: 3025 = 3000 + 25`), and every operation is recorded in [data_quality_log.csv](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/reports/data_quality_log.csv).

---

## 2. Python Exploratory Analysis (`python/analysis.py` & Jupyter Notebook)
Using **Pandas**, **NumPy**, **SciPy**, **Matplotlib**, and **Seaborn**:
- **Student-Level Aggregation:** Computes each student's overall average marks, overall percentage, weighted attendance percentage (`SUM(attended) / SUM(total) * 100`), letter grade (`A`–`F`), pass/fail status (`>= 40%`), and academic attention flag (`< 40%` marks OR `< 75%` attendance).
- **Statistical Correlation:** Evaluates Pearson correlation between student attendance percentage and average marks (`r = 0.7842, p = 2.59e-53`).
- **Visualizations:** Generates 6 high-resolution PNG charts in `reports/charts/` and exports all KPI metrics to [kpis.json](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/reports/kpis.json).
- **Interactive Notebook:** [Student_Performance_Analysis.ipynb](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/notebooks/Student_Performance_Analysis.ipynb) documents and executes the complete workflow end-to-end.

---

## 3. SQL and Oracle PL/SQL Implementation
- **Schema (`sql/schema.sql`):** Implements the 4 core 3NF tables (`Students`, `Subjects`, `Marks`, `Attendance`) plus `Verification_20_Students`, CHECK constraints, foreign keys, analytical indexes, and `vw_student_academic_summary` in SQLite-executable DDL alongside Oracle 19c+ compatible DDL.
- **Analytical Queries (`sql/queries.sql`):** Implements 8 SQL queries using `JOIN`, `GROUP BY`, `ORDER BY`, `CASE`, `SUM/AVG/COUNT/MIN/MAX`, subqueries/CTEs, window ranking (`RANK()`, `DENSE_RANK()`), and `LAG()` (tracking Mid-Term to End-Term score progression per student and subject).
- **Oracle PL/SQL Grade Procedure (`sql/grade_procedure.sql`):** Defines a configurable `Grade_Scale` table, `Grade_Audit_Results` output table, and stored procedure `calculate_student_grade` with NULL handling, range validation (`0 <= marks <= maximum_marks`), percentage calculation, and A–F grade assignment. *(Note: Local SQL execution was tested on SQLite 3.50.4; Oracle PL/SQL compilation was not run locally because an Oracle Database instance is not installed on this machine, and grading logic was cross-verified 20/20 against Python and Excel.)*

---

## 4. Excel Automation and Verification (`excel/Student_Performance_Analysis.xlsx`)
Generated automatically using `openpyxl` (`python/build_excel.py`) and recalculated via Microsoft Excel:
- **6 Worksheets:** `Student Data`, `Marks Data`, `Attendance Data`, `Grade Verification`, `Subject Summary`, and `KPI Summary`.
- **Dynamic Formulas:** Uses `AVERAGEIF`, `SUMIF`, `COUNTIF`, `COUNTIFS`, `AVERAGE`, `SUM`, and nested `IF` grading rules.
- **Conditional Formatting & Tables:** Formatted Excel Tables (`tbl_Students`, `tbl_Marks`, `tbl_Attendance`, `tbl_GradeVerification`, `tbl_SubjectSummary`) highlight failing marks (`<40%`), low attendance (`<75%`), and at-risk students.
- **20-Student Grade Verification:** Confirms **20 / 20 exact matches** between Excel formula grades and Python/PLSQL grading rules across every grade boundary (`0, 24, 32, 39, 40, 45, 52, 59, 60, 64, 69, 70, 75, 79, 80, 84, 89, 90, 96, 100`).
