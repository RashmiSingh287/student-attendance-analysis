# Problem Statement — Student Performance and Attendance Dashboard

## 1. Problem Statement

Educational institutions commonly store student examination marks and classroom attendance in separate spreadsheets or disconnected academic registers, which prevents faculty and administrators from seeing the complete academic picture of a student in one place. Because raw academic records often contain missing values, duplicate entries, inconsistent text formatting, and out-of-range values, manual reporting becomes slow, error-prone, and unreliable. Consequently, teachers struggle to detect early warning signs—such as low attendance (<75%), declining exam scores, or difficult subjects—in time to provide targeted academic support.

---

## 2. Measurable Objectives

1. **Data Integration & Cleaning:** Integrate student, subject, marks, and attendance datasets using Python (Pandas/NumPy) and remove 100% of duplicate, null-key, out-of-range, and orphan foreign-key records while preserving all rejected rows in an audit log.
2. **Database & Grade Automation:** Design a normalized relational schema (and analytical star schema) with SQLite/Oracle-compatible SQL queries and a PL/SQL stored procedure to compute percentage scores and assign letter grades (A–F) with 100% accuracy verified against manual Excel calculations.
3. **Exploratory & Statistical Analysis:** Compute at least 12 core academic KPIs, evaluate the Pearson correlation between attendance percentage and marks obtained, and generate 5+ publication-ready visualizations to uncover performance trends across subjects, classes, and exams.
4. **Interactive Decision Dashboard:** Deliver an interactive 3-page Power BI dashboard (`.pbix`) with slicers, DAX measures, and student drill-through capability so faculty can filter at-risk students (<40% marks or <75% attendance) in seconds.

---

## 3. Five Key Business Questions

1. What is the overall academic performance of students across classes, semesters, and examinations?
2. Is classroom attendance positively related to academic performance (marks obtained)?
3. Which subjects have the lowest average marks and highest failure rates?
4. Which students have attendance below the mandatory 75% threshold?
5. Which students require immediate academic attention (failing marks, low attendance, or both)?

---

## 4. Project Scope

- **In Scope:**
  - Synthetic academic data generation (~250 students, 6 subjects, multiple classes/sections, semesters, and exams) with controlled data-quality defects for demonstrating real-world cleaning.
  - Automated data cleaning, rejection logging, and quality auditing in Python.
  - Relational & star-schema database design (`schema.sql`), analytical SQL queries (`queries.sql`), and an Oracle PL/SQL grade-calculation procedure (`grade_procedure.sql`) verified via a 20-student test dataset.
  - Exploratory data analysis (`analysis.py`, `kpis.json`, charts, and a fully executed Jupyter Notebook).
  - Excel workbook (`Student_Performance_Analysis.xlsx`) with dynamic formulas, conditional formatting, and 20-student manual grade verification.
  - Interactive 3-page Power BI dashboard (`Student_Performance_Dashboard.pbix`) with DAX measures, slicers, and drill-through.

- **Out of Scope:**
  - Live integration with an external college ERP/LMS portal or real-time biometric attendance hardware.
  - Predictive machine-learning models for dropout forecasting (noted under future scope).
  - Storing personally identifiable sensitive student data (synthetic records are used exclusively).

---

## 5. Project Assumptions

1. A passing threshold of **40%** of maximum marks applies uniformly across subjects.
2. The minimum acceptable attendance requirement is **75%** of total classes conducted.
3. Each student belongs to a single primary class, section, and current semester in the `Students` dimension table.
4. Marks and attendance records link strictly to valid `student_id` and `subject_id` keys after cleaning.
5. Synthetic data generated with a fixed random seed faithfully models realistic academic distributions and attendance-performance correlations.

---

## 6. Project Limitations

1. **Synthetic Data:** The dataset is programmatically generated rather than exported from a live university database, so institutional anomalies not modeled in the generator are excluded.
2. **Oracle Environment Availability:** Where a local Oracle Database instance is not installed, SQL execution is validated locally on SQLite while Oracle PL/SQL syntax and logic are verified through equivalent Python/Excel cross-checks and syntax review.
3. **Static Snapshot:** Data refreshes rely on batch CSV/SQL runs rather than real-time streaming updates.

---

## 7. Expected Outcomes

- A clean, auditable academic dataset free of structural and range anomalies (`data/clean/` and `data/rejected/`).
- Verified KPI metrics (`reports/kpis.json`) quantifying pass/fail rates, low-attendance counts, subject difficulty, and attendance-marks correlation.
- Automated Excel and SQL/PLSQL grading outputs showing 100% agreement across Python, Excel, and SQL calculations on the 20-student verification cohort.
- A ready-to-present, 3-page interactive Power BI dashboard enabling quick identification of at-risk students and underperforming subjects.
