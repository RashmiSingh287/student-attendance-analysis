# Student Performance and Attendance Dashboard

An end-to-end **Academic Data Analytics** project that integrates student examination marks and classroom attendance records, cleans data anomalies in Python, models relational and analytical schemas in SQL/Oracle PL/SQL, validates grading logic in Microsoft Excel, and delivers an interactive 3-page Power BI dashboard.

---

## 1. Problem Statement
Educational institutions commonly store student examination marks and classroom attendance in separate spreadsheets or disconnected academic registers, which prevents faculty and administrators from seeing the complete academic picture of a student in one place. Because raw academic records often contain missing values, duplicate entries, inconsistent text formatting, and out-of-range values, manual reporting becomes slow, error-prone, and unreliable. Consequently, teachers struggle to detect early warning signsâ€”such as low attendance (<75%), declining exam scores, or difficult subjectsâ€”in time to provide targeted academic support.

---

## 2. Objectives
1. **Data Integration & Cleaning:** Clean raw student, subject, marks, and attendance records using Python (Pandas) while logging every rejected row without silent deletions.
2. **Database & Grade Automation:** Build a normalized 3NF relational schema, analytical SQL queries, and an Oracle PL/SQL grade-calculation procedure, with grading logic cross-verified using Python and Excel.
3. **Exploratory & Statistical Analysis:** Compute 12 core academic KPIs, evaluate attendance-vs-marks correlation, and generate clear analytical charts and a reproducible Jupyter Notebook.
4. **Interactive Decision Dashboard:** Deliver an actual Power BI Desktop dashboard (`.pbix` and `.pbip`) with DAX measures, slicers, and student drill-through.

---

## 3. Technologies Used
| Technology | Purpose |
|---|---|
| **Python 3 (Pandas, NumPy, SciPy)** | Synthetic data generation, data cleaning, KPI computation, correlation analysis |
| **Matplotlib & Seaborn** | Statistical plots and ER diagram generation |
| **Jupyter Notebook** | Interactive exploratory analysis and findings walkthrough |
| **Microsoft Excel (`openpyxl` + COM)** | Automated 6-sheet workbook, Excel Tables, formulas, conditional formatting, 20-student verification |
| **SQL (SQLite) & Oracle PL/SQL** | Relational schema (`schema.sql`), 8 analytical queries (`queries.sql`), grade stored procedure (`grade_procedure.sql`) |
| **Power BI Desktop (Power Query, TMDL, PBIR, DAX)** | Interactive 3-page dashboard + drill-through (`.pbix` & `.pbip`) |
| **Streamlit & Plotly** | Optional interactive web dashboard (`app/streamlit_app.py`) |
| **Git & GitHub** | Version control |

---

## 4. Key Features & Dashboard Pages
- **Automated Data Quality Auditing:** Detects and isolates duplicate keys, missing fields, invalid dates, negative/excess marks, negative/excess attendance, and invalid foreign keys into `data/rejected/`, logging all actions in [data_quality_log.csv](reports/data_quality_log.csv).
- **Power BI Page 1 â€” Overall Performance:** Total Students (`250`), Average Marks (`60.45`), Pass Percentage (`88.8%`), Average Attendance (`77.3%`), Grade Distribution (`Aâ€“F`), Performance Bands, and Class-Wise Average Marks.
- **Power BI Page 2 â€” Attendance Analysis:** Average Attendance, Students Below 75% (`93`), Students Requiring Attention (`93`), Attendance Distribution bands, Attendance vs. Average Marks scatter plot (250 students), and Class-Wise Attendance.
- **Power BI Page 3 â€” Student & Subject Analysis:** Subject-Wise Average Marks, Subject-Wise Pass Percentage, Grade Distribution donut, Top Performing Students, Students Requiring Academic Attention, and Student Details Table.
- **Drill-Through â€” Student Profile:** Right-click any student row to inspect individual subject and exam performance.
- **Global Slicers:** Filter dynamically by `Class`, `Section`, `Semester`, `Subject`, and `Exam Type`.

---

## 5. Dataset Description
Generated reproducibly using fixed random seed `42` (`python/generate_dataset.py`):
- **`students.csv`:** `258` raw rows -> **`250` clean** + `8` rejected (`STU001`â€“`STU250` across `B.Tech CSE`, `B.Tech Data Science`, `B.Tech AI & ML`; Sections `A/B/C`; Semesters `Sem 3/Sem 4`).
- **`subjects.csv`:** **`6` core subjects** (`SUB101`â€“`SUB106`, max marks `100`, passing marks `40`).
- **`marks.csv`:** `3,028` raw rows -> **`3,000` clean** + `28` rejected (`Mid-Term` & `End-Term` exams).
- **`attendance.csv`:** `3,025` raw rows -> **`3,000` clean** + `25` rejected (subject-wise attendance checkpoints).
- **`verification_20_students.csv`:** `20` boundary-case students (`VER001`â€“`VER020`) spanning grades `A` through `F` (`0` to `100` marks).

---

## 6. Project Structure
```text
student-attendance-analysis/
â”œâ”€â”€ app/
â”‚   â””â”€â”€ streamlit_app.py
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/
â”‚   â”œâ”€â”€ clean/
â”‚   â””â”€â”€ rejected/
â”œâ”€â”€ documentation/
â”‚   â”œâ”€â”€ problem_statement.md
â”‚   â”œâ”€â”€ synopsis.md
â”‚   â”œâ”€â”€ SRS.md
â”‚   â”œâ”€â”€ database_design.md
â”‚   â”œâ”€â”€ methodology_and_implementation.md
â”‚   â”œâ”€â”€ powerbi_dashboard.md
â”‚   â”œâ”€â”€ results_and_conclusion.md
â”‚   â”œâ”€â”€ data_dictionary.xlsx
â”‚   â””â”€â”€ ER_Diagram.png
â”œâ”€â”€ excel/
â”‚   â””â”€â”€ Student_Performance_Analysis.xlsx
â”œâ”€â”€ notebooks/
â”‚   â””â”€â”€ Student_Performance_Analysis.ipynb
â”œâ”€â”€ powerbi/
â”‚   â”œâ”€â”€ Student_Performance_Dashboard.pbix
â”‚   â”œâ”€â”€ Student_Performance_Dashboard.pbip
â”‚   â”œâ”€â”€ Student_Performance_Dashboard.Report/
â”‚   â””â”€â”€ Student_Performance_Dashboard.SemanticModel/
â”œâ”€â”€ python/
â”‚   â”œâ”€â”€ generate_dataset.py
â”‚   â”œâ”€â”€ data_cleaning.py
â”‚   â”œâ”€â”€ analysis.py
â”‚   â”œâ”€â”€ build_data_dictionary.py
â”‚   â””â”€â”€ build_excel.py
â”œâ”€â”€ reports/
â”‚   â”œâ”€â”€ charts/
â”‚   â”œâ”€â”€ powerbi_screenshots/
â”‚   â”œâ”€â”€ kpis.json
â”‚   â”œâ”€â”€ data_quality_log.csv
â”‚   â”œâ”€â”€ verification_python_grades.csv
â”‚   â””â”€â”€ verification_report.md
â”œâ”€â”€ sql/
â”‚   â”œâ”€â”€ schema.sql
â”‚   â”œâ”€â”€ queries.sql
â”‚   â””â”€â”€ grade_procedure.sql
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
```

---

## 7. Installation & Execution Instructions

### Prerequisites
- Python 3.10+
- Microsoft Excel (optional, for live formula recalculation)
- Microsoft Power BI Desktop (to open `.pbix` / `.pbip`)

### Setup & Run Pipeline
```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Generate synthetic raw datasets (with controlled quality issues)
python python/generate_dataset.py

# 3. Clean datasets and produce audit logs
python python/data_cleaning.py

# 4. Run Python EDA, KPI calculations, and chart generation
python python/analysis.py

# 5. Generate Excel Data Dictionary and Automated Excel Workbook
python python/build_data_dictionary.py
python python/build_excel.py

# 6. Execute Jupyter Notebook (optional re-run)
jupyter nbconvert --to notebook --execute --inplace notebooks/Student_Performance_Analysis.ipynb

# 7. Launch optional Streamlit web dashboard
streamlit run app/streamlit_app.py
```

---

## 8. Database & Power BI Details
- **Database Schema:** [schema.sql](sql/schema.sql) defines `Students`, `Subjects`, `Marks`, `Attendance`, and `Verification_20_Students` with SQLite-compatible DDL, tested successfully using SQLite. See [ER_Diagram.png](documentation/ER_Diagram.png) and [database_design.md](documentation/database_design.md).
- **SQL & PL/SQL:** [queries.sql](sql/queries.sql) includes 8 analytical queries (`JOIN`, `GROUP BY`, `CASE`, `RANK()`, `DENSE_RANK()`, `LAG()`). [grade_procedure.sql](sql/grade_procedure.sql) provides the Oracle PL/SQL stored procedure `calculate_student_grade`.
- **Power BI Report:** Open [Student_Performance_Dashboard.pbix](powerbi/Student_Performance_Dashboard.pbix) directly in Power BI Desktop (or open [Student_Performance_Dashboard.pbip](powerbi/Student_Performance_Dashboard.pbip) for source-controlled TMDL/PBIR).

---

## 9. Dashboard Screenshots

### Overall Performance (Page 1)
![Overall Performance](reports/powerbi_screenshots/overall_performance.png)

### Attendance Analysis (Page 2)
![Attendance Analysis](reports/powerbi_screenshots/attendance_analysis.png)

### Student & Subject Analysis (Page 3)
![Student and Subject Analysis](reports/powerbi_screenshots/student_subject_analysis.png)

---

## 10. Key Results
- **Total Students:** `250` across **6** core subjects (`3,000` marks records, `3,000` attendance records).
- **Overall Average Marks:** `60.45 / 100` (`88.8%` overall pass rate â€” `222` passed, `28` failed).
- **Average Attendance:** `77.26%` (`93` students below `75%` attendance; `93` students requiring academic attention).
- **Attendance vs. Marks Correlation:** Strong positive linear correlation (**Pearson `r = 0.7842`**, **`p = 2.59e-53`**).
- **Lowest Performing Subjects:** *Probability & Statistics* (`52.39` avg, `77.0%` pass) and *Discrete Mathematics* (`54.91` avg, `82.4%` pass).
- **Highest Performing Subjects:** *Python for Data Science* (`66.05` avg, `92.6%` pass) and *Database Management Systems* (`64.77` avg, `91.4%` pass).
- **Grade Distribution:** `A: 8 (3.2%)`, `B: 18 (7.2%)`, `C: 46 (18.4%)`, `D: 58 (23.2%)`, `E: 92 (36.8%)`, `F: 28 (11.2%)`.

---

## 11. Limitations
1. Uses synthetically generated academic records (`SEED = 42`) rather than live institutional ERP feeds.
2. Oracle PL/SQL (`grade_procedure.sql`) could not be executed in an Oracle engine locally because Oracle Database is not installed on the test machine; SQL execution was verified on SQLite 3.50.4 and grading logic was cross-verified 20/20 across Excel and Python.
3. Power BI CSV source paths in the `.pbip` M queries point to the local workspace directory (`data/clean/*.csv`), while the `.pbix` embeds the cached refreshed dataset directly.

