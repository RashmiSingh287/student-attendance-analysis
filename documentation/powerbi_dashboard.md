# Power BI Dashboard Documentation

## 1. Overview
The interactive Power BI report is delivered in both formats inside `powerbi/`:
- **Power BI Desktop Report (`.pbix`):** [Student_Performance_Dashboard.pbix](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/powerbi/Student_Performance_Dashboard.pbix) (self-contained binary with cached data, verified at 199,979 bytes).
- **Power BI Project (`.pbip`):** [Student_Performance_Dashboard.pbip](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/powerbi/Student_Performance_Dashboard.pbip) using **TMDL** (`Student_Performance_Dashboard.SemanticModel/`) and **PBIR** (`Student_Performance_Dashboard.Report/`) for clean Git version control.

---

## 2. Power Query Transformations & Data Model
1. **Source Ingestion (`data/clean/*.csv`):**
   - `Students`, `Subjects`, `Marks`, and `Attendance` are imported via Power Query M (`Csv.Document`, `Table.PromoteHeaders`, `Table.TransformColumnTypes`).
   - `Students` additionally uses `Table.Group`, `Table.NestedJoin`, `Table.ExpandTableColumn`, and `Table.AddColumn` in Power Query M to compute student-level `Overall Avg Marks`, `Overall Attendance Pct`, `Overall Grade` (A–F), `Performance Band`, `Attendance Band`, `Result Status`, and `Attention Flag` without introducing DAX circular dependencies.
2. **Date Table (`DimDate`):**
   - Generated via `CALENDAR(DATE(2025, 7, 1), DATE(2026, 6, 30))` with `Year`, `MonthNumber`, `MonthName` (sorted by `MonthNumber`), `Quarter`, and `YearMonth`, and marked as a Date Table (`dataCategory: Time`, `isKey` on `Date`).
3. **Star Schema Relationships (6 Active 1-to-Many Links):**
   - `Students[student_id]` `1 -> *` `Marks[student_id]`
   - `Students[student_id]` `1 -> *` `Attendance[student_id]`
   - `Subjects[subject_id]` `1 -> *` `Marks[subject_id]`
   - `Subjects[subject_id]` `1 -> *` `Attendance[subject_id]`
   - `DimDate[Date]` `1 -> *` `Marks[exam_date]`
   - `DimDate[Date]` `1 -> *` `Attendance[attendance_date]`

---

## 3. DAX Measures (`_Measures` Table)
- `Total Students = DISTINCTCOUNT(Students[student_id])` -> `250`
- `Total Subjects = DISTINCTCOUNT(Subjects[subject_id])` -> `6`
- `Average Marks = AVERAGE(Marks[marks_obtained])` -> `60.45`
- `Students Passed = COUNTROWS(FILTER(VALUES(Students[student_id]), CALCULATE(AVERAGE(Marks[marks_obtained])) >= 40))` -> `222`
- `Students Failed = COUNTROWS(FILTER(VALUES(Students[student_id]), CALCULATE(AVERAGE(Marks[marks_obtained])) < 40))` -> `28`
- `Pass Percentage = DIVIDE([Students Passed], [Total Students], 0)` -> `88.8%`
- `Fail Percentage = DIVIDE([Students Failed], [Total Students], 0)` -> `11.2%`
- `Average Attendance = DIVIDE(SUM(Attendance[attended_classes]), SUM(Attendance[total_classes]), 0)` -> `77.3%` (`77.26%`)
- `Low Attendance Students = COUNTROWS(FILTER(VALUES(Students[student_id]), CALCULATE(DIVIDE(SUM(Attendance[attended_classes]), SUM(Attendance[total_classes]), 0)) < 0.75))` -> `93`
- `Students Requiring Attention = COUNTROWS(FILTER(VALUES(Students[student_id]), CALCULATE(AVERAGE(Marks[marks_obtained])) < 40 || CALCULATE(DIVIDE(SUM(Attendance[attended_classes]), SUM(Attendance[total_classes]), 0)) < 0.75))` -> `93`
- `Subject-wise Average Marks = CALCULATE(AVERAGE(Marks[marks_obtained]))`
- `Subject-wise Pass Percentage = DIVIDE(COUNTROWS(FILTER(Marks, Marks[marks_obtained] >= RELATED(Subjects[passing_marks]))), COUNTROWS(Marks), 0)`
- `Overall Performance`: Classifies average marks into `Excellent` (>=75), `Good` (60–74.99), `Average` (40–59.99), or `Needs Attention` (<40).

---

## 4. Dashboard Pages & Interactive Features
All three main pages share a top slicer bar (`Class`, `Section`, `Semester`, `Subject`, `Exam Type`):

1. **Page 1 — Overall Performance** ([overall_performance.png](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/reports/powerbi_screenshots/overall_performance.png))
   - KPI Cards: Total Students (`250`), Average Marks (`60.45`), Pass Percentage (`88.8%`), Average Attendance (`77.3%`).
   - Charts: Grade Distribution (`A–F`), Performance Distribution bands, Class-Wise Average Marks (`B.Tech AI & ML: 59.63`, `B.Tech CSE: 59.97`, `B.Tech Data Science: 61.73`).
2. **Page 2 — Attendance Analysis** ([attendance_analysis.png](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/reports/powerbi_screenshots/attendance_analysis.png))
   - KPI Cards: Average Attendance (`77.3%`), Students Below 75% Attendance (`93`), Students Requiring Attention (`93`).
   - Charts: Attendance Distribution (`<60%: 36`, `60%-74%: 57`, `75%-84%: 74`, `85%-100%: 83`), Attendance % vs. Average Marks scatter plot (250 students colored by `PASS`/`FAIL`), Class-Wise Attendance %.
3. **Page 3 — Student & Subject Analysis** ([student_subject_analysis.png](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/reports/powerbi_screenshots/student_subject_analysis.png))
   - Charts: Subject-Wise Average Marks, Subject-Wise Pass Percentage, Grade Distribution donut chart.
   - Tables: Top Performing Students (descending), Students Requiring Academic Attention (filtered), and Student Details Table.
4. **Drill-Through Page — Student Profile** ([student_profile_drillthrough.png](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/reports/powerbi_screenshots/student_profile_drillthrough.png))
   - Configured with drill-through on `Students[student_id]`: right-clicking any student in the tables navigates to their individual subject and exam-type breakdown.
