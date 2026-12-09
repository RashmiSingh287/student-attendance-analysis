# Database Design — Student Performance and Attendance Dashboard

## 1. Overview
The database architecture supports both **transactional integrity** (via a normalized Third Normal Form (3NF) relational schema in `sql/schema.sql`) and **high-speed analytical reporting** (via a Star Schema modeled in Power BI Desktop).

---

## 2. Normalized Relational Model (3NF)

### Entities and Attributes
1. **Students (`student_id` PK)**
   - `student_id` (`VARCHAR(10)`): Unique student identifier (e.g., `STU001`).
   - `student_name` (`VARCHAR(100)`): Standardized student full name.
   - `class` (`VARCHAR(50)`): Academic branch (`B.Tech CSE`, `B.Tech Data Science`, `B.Tech AI & ML`).
   - `section` (`CHAR(1)`): Section (`A`, `B`, `C`).
   - `semester` (`VARCHAR(10)`): Semester (`Sem 3`, `Sem 4`).
   - `enrollment_date` (`DATE`): Enrollment date.

2. **Subjects (`subject_id` PK)**
   - `subject_id` (`VARCHAR(10)`): Unique subject identifier (e.g., `SUB101`).
   - `subject_name` (`VARCHAR(100)`): Subject title.
   - `subject_code` (`VARCHAR(15)` UNIQUE): University course code (e.g., `CS201`).
   - `maximum_marks` (`INTEGER`): Maximum score (`100`).
   - `passing_marks` (`INTEGER`): Passing score (`40`).

3. **Marks (`marks_id` PK)**
   - `marks_id` (`VARCHAR(12)`): Unique exam mark record ID.
   - `student_id` (`VARCHAR(10)` FK -> `Students.student_id`).
   - `subject_id` (`VARCHAR(10)` FK -> `Subjects.subject_id`).
   - `exam_type` (`VARCHAR(20)`): `Mid-Term` or `End-Term`.
   - `marks_obtained` (`INTEGER`): Checked `0 <= marks_obtained <= maximum_marks`.
   - `maximum_marks` (`INTEGER`): Checked `> 0`.
   - `exam_date` (`DATE`): Exam date.

4. **Attendance (`attendance_id` PK)**
   - `attendance_id` (`VARCHAR(12)`): Unique attendance checkpoint record ID.
   - `student_id` (`VARCHAR(10)` FK -> `Students.student_id`).
   - `subject_id` (`VARCHAR(10)` FK -> `Subjects.subject_id`).
   - `total_classes` (`INTEGER`): Checked `> 0`.
   - `attended_classes` (`INTEGER`): Checked `0 <= attended_classes <= total_classes`.
   - `attendance_date` (`DATE`): Checkpoint date.

### Why 3NF?
- **No Repeating Groups (1NF):** Every column holds atomic values.
- **No Partial Dependencies (2NF):** Every table has a single-column primary key (`student_id`, `subject_id`, `marks_id`, `attendance_id`).
- **No Transitive Dependencies (3NF):** Subject details (`subject_name`, `subject_code`, `passing_marks`) reside solely in `Subjects` rather than being duplicated in `Marks` or `Attendance`, and student attributes (`class`, `section`, `semester`) reside solely in `Students`.

---

## 3. Analytical Star Schema (Power BI)

In Power BI, the cleaned tables form a **Dual-Fact Star Schema** sharing three conformed dimensions:
- **Dimension Tables:**
  - `Students` (`student_id` PK)
  - `Subjects` (`subject_id` PK)
  - `DimDate` (`Date` PK, marked as Date Table, covering `2025-07-01` to `2026-06-30`)
- **Fact Tables:**
  - `Marks` (grain: one row per student, subject, exam_type)
  - `Attendance` (grain: one row per student, subject, attendance checkpoint)
- **Relationships (1-to-Many, Single Cross-Filter Direction):**
  - `Students[student_id]` `1 -> *` `Marks[student_id]`
  - `Students[student_id]` `1 -> *` `Attendance[student_id]`
  - `Subjects[subject_id]` `1 -> *` `Marks[subject_id]`
  - `Subjects[subject_id]` `1 -> *` `Attendance[subject_id]`
  - `DimDate[Date]` `1 -> *` `Marks[exam_date]`
  - `DimDate[Date]` `1 -> *` `Attendance[attendance_date]`

This conformed star schema allows slicers on `Students` (Class, Section, Semester), `Subjects` (Subject), `Marks` (Exam Type), and `DimDate` (Month/Quarter/Year) to filter both academic scores and attendance seamlessly without ambiguous many-to-many paths.

---

## 4. Constraints & Indexing
- `CHECK` constraints enforce valid sections, semesters, exam types, non-negative marks (`<= maximum_marks`), and valid attendance (`0 <= attended_classes <= total_classes`).
- Foreign key indexes (`idx_marks_student`, `idx_marks_subject`, `idx_attendance_student`, `idx_attendance_subject`) accelerate joins and aggregations.

---

## 5. Visual Diagram
See [ER_Diagram.png](file:///C:/Users/RASHMI/OneDrive/Desktop/project/student-attendance-analysis/documentation/ER_Diagram.png) for the complete entity-relationship and star-schema visual diagram.
