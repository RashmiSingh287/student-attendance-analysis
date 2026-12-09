# Software Requirements Specification (SRS)
## Student Performance and Attendance Dashboard

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, and system requirements for the **Student Performance and Attendance Dashboard**. It serves as a technical blueprint for implementation, testing, and academic evaluation.

### 1.2 Document Conventions
- **FR#** denotes Functional Requirements.
- **NFR#** denotes Non-Functional Requirements.
- Priority levels: **High**, **Medium**, **Low**.

---

## 2. Overall Description

The system is an end-to-end academic data analytics pipeline that ingests raw student, subject, marks, and attendance CSV files, cleans and audits data anomalies using Python, stores and queries structured records via SQL/PLSQL, validates grading logic in Excel, and presents interactive insights in a Power BI dashboard.

---

## 3. Project Perspective

The project operates as a standalone, reproducible desktop analytics solution designed for B.Tech academic evaluation. It bridges raw tabular data files with relational database storage and executive BI visualization without requiring cloud infrastructure or external ERP APIs.

---

## 4. Users

| User Role | Primary Responsibilities & Needs |
|---|---|
| **Faculty / Subject Teachers** | Monitor subject-wise averages, identify students scoring <40% or attending <75% classes. |
| **Class Advisors / Mentors** | Track section-wise and student-wise academic risk and intervene early. |
| **Academic Administrators / HOD** | Compare performance across semesters, classes, and examinations at an aggregate level. |
| **Data Analyst / Student Developer** | Maintain Python pipelines, SQL/PLSQL scripts, Excel validation sheets, and Power BI models. |

---

## 5. Assumptions

1. Passing marks equal 40% of a subject's maximum marks (100 marks -> 40 passing marks).
2. Minimum required attendance is 75% of total classes conducted.
3. Grading follows a standard 6-tier scale: A (90–100), B (80–89), C (70–79), D (60–69), E (40–59), F (<40).
4. Synthetic data generated with fixed seed (`42`) accurately simulates academic distributions and common data-entry errors.

---

## 6. Constraints

1. Only specified open-source Python libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`, `openpyxl`, `jupyter`, `streamlit`), SQLite/Oracle SQL, Excel, and Power BI Desktop may be used.
2. Local SQL testing uses SQLite if Oracle Database is not installed locally; Oracle PL/SQL scripts must remain syntactically valid for Oracle 19c+.
3. All file paths inside the repository must remain relative and GitHub-compatible.

---

## 7. Functional Requirements

| ID | Requirement Description | Priority | Verification Criteria |
|---|---|---|---|
| **FR1** | Generate reproducible synthetic raw datasets (`students.csv`, `subjects.csv`, `marks.csv`, `attendance.csv`) plus a 20-student verification dataset with injected anomalies using a fixed seed. | High | Script runs cleanly and outputs all 4 main raw CSVs (~250 students) and 20-student verification CSVs with documented defects. |
| **FR2** | Clean raw datasets by detecting duplicates, handling nulls, validating marks (`0 <= marks <= max_marks`), validating attendance (`0 <= attended <= total > 0`), standardizing text, validating dates, and enforcing foreign keys. | High | `data_cleaning.py` produces `data/clean/*.csv`, `data/rejected/*.csv`, and `reports/data_quality_log.csv` with zero invalid rows in clean files. |
| **FR3** | Define a normalized relational schema and star schema with PKs, FKs, data types, and constraints in `sql/schema.sql` (SQLite + Oracle DDL). | High | Schema executes without errors in SQLite and passes DDL inspection for Oracle compatibility. |
| **FR4** | Implement at least 7 analytical SQL queries using JOIN, GROUP BY, ORDER BY, CASE, aggregates, subqueries, window functions, and LAG. | High | All 7+ queries in `sql/queries.sql` execute successfully against the cleaned SQLite database and return accurate rows. |
| **FR5** | Develop an Oracle PL/SQL stored procedure (`sql/grade_procedure.sql`) that computes percentage, assigns grades A–F, and handles NULL or invalid marks. | High | Procedure logic verified against 20-student manual Excel grades with 100% match rate. |
| **FR6** | Compute 12 academic KPIs and correlation metrics in `python/analysis.py`, export `reports/kpis.json`, and generate 5+ charts in `reports/charts/`. | High | `kpis.json` contains all 12 KPIs and all 5+ PNG charts render clearly with titles, labels, and legends. |
| **FR7** | Provide an executable Jupyter Notebook (`notebooks/Student_Performance_Analysis.ipynb`) documenting the full workflow from ingestion to insights. | Medium | Notebook executes top-to-bottom via `nbclient`/`jupyter nbconvert` with zero errors. |
| **FR8** | Automate creation of `excel/Student_Performance_Analysis.xlsx` with 6 sheets, dynamic Excel formulas, conditional formatting, tables, and 20-student manual grade verification. | High | Workbook opens cleanly, all formulas evaluate without `#REF!`/`#VALUE!`, and grades match Python outputs 100%. |
| **FR9** | Build a 3-page interactive Power BI dashboard (`powerbi/Student_Performance_Dashboard.pbix`) with Date table, relationships, DAX measures, slicers, and drill-through. | High | `.pbix` opens in Power BI Desktop, data refreshes cleanly, DAX KPIs match `kpis.json`, and screenshots are captured. |
| **FR10** | Optionally provide a Streamlit web app (`app/streamlit_app.py`) displaying interactive filters, KPI cards, and charts. | Low | App launches without Python syntax or runtime errors when tested. |

---

## 8. Non-Functional Requirements

| ID | Requirement Description | Priority | Verification Criteria |
|---|---|---|---|
| **NFR1** | **Reproducibility:** Fixed random seed (`42`) ensures identical dataset generation and analysis results across runs. | High | Two consecutive runs of `generate_dataset.py` and `analysis.py` yield identical `kpis.json` metrics. |
| **NFR2** | **Data Integrity:** Zero records may be silently dropped during cleaning; every rejected row must be stored with a rejection reason. | High | `raw_count == clean_count + rejected_count` holds for every table. |
| **NFR3** | **Cross-Tool Consistency:** Core KPIs (total students, average marks, pass %, average attendance, grade counts) must match across Python, SQL, Excel, and Power BI. | High | Verification report confirms exact numerical alignment (within rounding tolerance). |
| **NFR4** | **Usability & Readability:** Code must be modular, commented, and beginner-friendly; dashboards must use consistent academic color palettes and legible labels. | Medium | Code review confirms docstrings/comments; screenshots confirm uncluttered dashboard layout. |
| **NFR5** | **Performance:** Python cleaning and analysis scripts shall complete end-to-end execution in under 30 seconds on standard desktop hardware. | Medium | Measured execution time of Python pipeline is < 30 seconds. |

---

## 9. Data Requirements

- **Entities:** `Students`, `Subjects`, `Marks`, `Attendance`, plus `DimDate` for Power BI time intelligence.
- **Referential Integrity:** Every `student_id` and `subject_id` in cleaned `Marks` and `Attendance` tables must exist in `Students` and `Subjects`.
- **Format:** UTF-8 encoded CSV files with ISO dates (`YYYY-MM-DD`).

---

## 10. System Requirements

- **Operating System:** Windows 10/11 (64-bit)
- **Python:** Python 3.10+ (tested on Python 3.14.1)
- **Tools:** Microsoft Excel, Microsoft Power BI Desktop (2.x+), SQLite 3 (built into Python), Git

---

## 11. Acceptance Criteria

The project is accepted when:
1. All raw, clean, rejected, and verification datasets exist and pass integrity checks.
2. Data cleaning logs account for 100% of injected anomalies.
3. SQL queries, PL/SQL procedure logic, Excel formulas, Python scripts, and Jupyter Notebook execute without errors and agree numerically.
4. Power BI dashboard `.pbix` contains all 3 required pages, working slicers, drill-through, and validated DAX measures, with screenshots saved.
5. Complete documentation and `reports/verification_report.md` are committed cleanly to the repository structure.
