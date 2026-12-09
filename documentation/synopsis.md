# Project Synopsis — Student Performance and Attendance Dashboard

## 1. Project Title
**Student Performance and Attendance Dashboard: An Integrated Academic Analytics System**

---

## 2. Problem Statement
Educational institutions often maintain student examination scores and attendance registers in isolated files containing formatting inconsistencies, missing entries, and duplicate records. This fragmentation prevents faculty from quickly detecting students with low attendance (<75%), failing grades (<40%), or underperforming subjects. This project builds an end-to-end academic analytics pipeline using Python, SQL/PLSQL, Excel, and Power BI to clean, integrate, verify, and visualize student performance and attendance data for timely academic intervention.

---

## 3. Objectives
1. Generate and clean realistic student, subject, marks, and attendance datasets while logging every rejected row.
2. Design a normalized relational database and star schema with analytical SQL queries and an Oracle PL/SQL grading procedure.
3. Perform exploratory data analysis (EDA) in Python and Jupyter Notebook to compute academic KPIs and statistical correlations.
4. Build an automated Excel verification workbook and an interactive 3-page Power BI dashboard for faculty and administrators.

---

## 4. Scope
The system covers end-to-end academic data processing for approximately 250 students across 6 core B.Tech subjects, multiple classes/sections, two semesters, and multiple examination types (Mid-Term and End-Term), plus a dedicated 20-student verification dataset. It spans raw data ingestion, cleaning, relational modeling, SQL/PLSQL grading, statistical visualization, Excel validation, and interactive BI reporting.

---

## 5. Data Sources
All datasets are synthetically generated using a reproducible Python script (`python/generate_dataset.py`, fixed random seed `42`):
- `students.csv` — Student demographic & enrollment details (250 main + 20 verification students).
- `subjects.csv` — Subject catalog, codes, maximum marks, and passing marks (6 subjects).
- `marks.csv` — Examination marks across Mid-Term and End-Term assessments.
- `attendance.csv` — Subject-wise total classes conducted and classes attended.

---

## 6. Technologies Used
- **Programming & Analysis:** Python 3, Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook
- **Database & Procedural Logic:** SQL (SQLite for local verification), Oracle PL/SQL (stored procedure)
- **Validation & Spreadsheets:** Microsoft Excel (`openpyxl` automation, formulas, conditional formatting)
- **Business Intelligence:** Power BI Desktop, Power Query (M), DAX
- **Version Control & Optional UI:** Git, GitHub, Streamlit

---

## 7. Expected Deliverables
1. Synthetic raw, cleaned, and rejected CSV datasets with a Data Quality Log (`reports/data_quality_log.csv`).
2. Python scripts (`generate_dataset.py`, `data_cleaning.py`, `analysis.py`), `kpis.json`, charts, and executed Jupyter Notebook.
3. Database schema (`schema.sql`), 7+ analytical queries (`queries.sql`), Oracle PL/SQL grading procedure (`grade_procedure.sql`), and ER diagram (`ER_Diagram.png`).
4. Automated Excel workbook (`Student_Performance_Analysis.xlsx`) and Data Dictionary (`data_dictionary.xlsx`).
5. Interactive 3-page Power BI report (`Student_Performance_Dashboard.pbix`) with screenshots.
6. Complete project documentation (`SRS.md`, `database_design.md`, `verification_report.md`, `README.md`).

---

## 8. Six-Week Implementation Plan

| Week | Phase | Key Activities |
|---|---|---|
| **Week 1** | Requirement Analysis & Design | Define problem statement, SRS, synopsis, data dictionary, and ER diagram. |
| **Week 2** | Data Generation & Cleaning | Build synthetic dataset generator with controlled errors; implement Pandas cleaning & audit logs. |
| **Week 3** | Database & SQL/PLSQL | Create normalized schema, star schema, analytical SQL queries, and Oracle PL/SQL grade procedure. |
| **Week 4** | Python EDA & Excel | Run statistical analysis, generate Matplotlib/Seaborn charts, build Jupyter notebook & Excel workbook. |
| **Week 5** | Power BI Dashboard | Build Power Query model, Date table, DAX measures, 3-page visual layout, slicers, and drill-through. |
| **Week 6** | Testing & Documentation | Cross-verify KPIs across Python/SQL/Excel/Power BI, write verification report, and finalize GitHub repo. |

---

## 9. Expected Outcomes
The completed system transforms fragmented academic records into actionable insights, quantifying pass/fail rates, subject difficulty, and the correlation between attendance and marks. Faculty can immediately identify students below the 75% attendance requirement or 40% passing threshold, reducing manual reporting effort and improving academic monitoring.
