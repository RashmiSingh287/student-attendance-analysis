-- =============================================================================
-- queries.sql
-- Analytical SQL Queries for Student Performance and Attendance Dashboard
-- Demonstrates: JOIN, GROUP BY, ORDER BY, CASE, Aggregates, Subqueries,
--               Window Functions (RANK, DENSE_RANK), and LAG()
-- =============================================================================

-- Q1: Student-wise Average Marks, Percentage, Grade, and Class Rank
-- Uses: JOIN, GROUP BY, ORDER BY, Aggregate Functions (AVG, COUNT), CASE, Window Function (RANK)
SELECT
    s.student_id,
    s.student_name,
    s.class,
    s.section,
    s.semester,
    COUNT(m.marks_id) AS exams_taken,
    ROUND(AVG(m.marks_obtained), 2) AS avg_marks,
    ROUND(AVG(m.marks_obtained * 100.0 / m.maximum_marks), 2) AS avg_percentage,
    CASE
        WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 90 THEN 'A'
        WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 80 THEN 'B'
        WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 70 THEN 'C'
        WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 60 THEN 'D'
        WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 40 THEN 'E'
        ELSE 'F'
    END AS overall_grade,
    RANK() OVER (
        PARTITION BY s.class
        ORDER BY AVG(m.marks_obtained * 100.0 / m.maximum_marks) DESC
    ) AS class_rank
FROM Students s
JOIN Marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.student_name, s.class, s.section, s.semester
ORDER BY avg_percentage DESC, s.student_id ASC;


-- Q2: Student-wise Attendance Percentage and Attendance Standing
-- Uses: JOIN, GROUP BY, SUM, CASE, ORDER BY
SELECT
    s.student_id,
    s.student_name,
    s.class,
    s.section,
    SUM(a.attended_classes) AS total_attended,
    SUM(a.total_classes) AS total_conducted,
    ROUND(SUM(a.attended_classes) * 100.0 / SUM(a.total_classes), 2) AS attendance_pct,
    CASE
        WHEN (SUM(a.attended_classes) * 100.0 / SUM(a.total_classes)) < 75.0 THEN 'Below 75% (Shortage)'
        WHEN (SUM(a.attended_classes) * 100.0 / SUM(a.total_classes)) < 85.0 THEN 'Satisfactory (75-85%)'
        ELSE 'Good (>=85%)'
    END AS attendance_status
FROM Students s
JOIN Attendance a ON s.student_id = a.student_id
GROUP BY s.student_id, s.student_name, s.class, s.section
ORDER BY attendance_pct ASC, s.student_id ASC;


-- Q3: Subject-wise Average Marks, Pass Rate, and Difficulty Ranking
-- Uses: JOIN, GROUP BY, AVG, MIN, MAX, CASE, Window Function (DENSE_RANK)
SELECT
    sub.subject_id,
    sub.subject_code,
    sub.subject_name,
    COUNT(m.marks_id) AS total_exam_records,
    ROUND(AVG(m.marks_obtained), 2) AS avg_marks,
    MIN(m.marks_obtained) AS min_marks,
    MAX(m.marks_obtained) AS max_marks,
    ROUND(
        SUM(CASE WHEN m.marks_obtained >= sub.passing_marks THEN 1 ELSE 0 END) * 100.0 / COUNT(m.marks_id),
        2
    ) AS pass_percentage,
    DENSE_RANK() OVER (ORDER BY AVG(m.marks_obtained) ASC) AS difficulty_rank
FROM Subjects sub
JOIN Marks m ON sub.subject_id = m.subject_id
GROUP BY sub.subject_id, sub.subject_code, sub.subject_name
ORDER BY avg_marks ASC;


-- Q4: Students Below Passing Marks (<40% overall or in specific exam records)
-- Uses: Subquery, JOIN, GROUP BY, HAVING, ORDER BY
SELECT
    stu_perf.student_id,
    stu_perf.student_name,
    stu_perf.class,
    stu_perf.section,
    stu_perf.avg_percentage,
    stu_perf.failed_exam_count
FROM (
    SELECT
        s.student_id,
        s.student_name,
        s.class,
        s.section,
        ROUND(AVG(m.marks_obtained * 100.0 / m.maximum_marks), 2) AS avg_percentage,
        SUM(CASE WHEN m.marks_obtained < sub.passing_marks THEN 1 ELSE 0 END) AS failed_exam_count
    FROM Students s
    JOIN Marks m ON s.student_id = m.student_id
    JOIN Subjects sub ON m.subject_id = sub.subject_id
    GROUP BY s.student_id, s.student_name, s.class, s.section
) AS stu_perf
WHERE stu_perf.avg_percentage < 40.0 OR stu_perf.failed_exam_count > 0
ORDER BY stu_perf.avg_percentage ASC, stu_perf.failed_exam_count DESC;


-- Q5: Students with Attendance Below 75% (Plus Their Average Marks)
-- Uses: CTE / Subqueries, JOIN, GROUP BY, ORDER BY
WITH StudentAtt AS (
    SELECT
        student_id,
        ROUND(SUM(attended_classes) * 100.0 / SUM(total_classes), 2) AS attendance_pct
    FROM Attendance
    GROUP BY student_id
),
StudentAvgMarks AS (
    SELECT
        student_id,
        ROUND(AVG(marks_obtained * 100.0 / maximum_marks), 2) AS avg_marks_pct
    FROM Marks
    GROUP BY student_id
)
SELECT
    s.student_id,
    s.student_name,
    s.class,
    s.section,
    s.semester,
    sa.attendance_pct,
    sm.avg_marks_pct,
    CASE
        WHEN sa.attendance_pct < 75.0 AND sm.avg_marks_pct < 40.0 THEN 'Critical (Low Attendance & Fail)'
        WHEN sa.attendance_pct < 75.0 THEN 'Warning (Low Attendance < 75%)'
        ELSE 'Normal'
    END AS attention_flag
FROM Students s
JOIN StudentAtt sa ON s.student_id = sa.student_id
JOIN StudentAvgMarks sm ON s.student_id = sm.student_id
WHERE sa.attendance_pct < 75.0
ORDER BY sa.attendance_pct ASC;


-- Q6: Grade Distribution Across All Student Overall Averages (and Exam Records)
-- Uses: Subquery, CASE, GROUP BY, Window Function (SUM() OVER())
WITH StudentGrades AS (
    SELECT
        s.student_id,
        ROUND(AVG(m.marks_obtained * 100.0 / m.maximum_marks), 2) AS avg_pct,
        CASE
            WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 90 THEN 'A'
            WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 80 THEN 'B'
            WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 70 THEN 'C'
            WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 60 THEN 'D'
            WHEN AVG(m.marks_obtained * 100.0 / m.maximum_marks) >= 40 THEN 'E'
            ELSE 'F'
        END AS grade
    FROM Students s
    JOIN Marks m ON s.student_id = m.student_id
    GROUP BY s.student_id
)
SELECT
    grade,
    COUNT(*) AS student_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_students
FROM StudentGrades
GROUP BY grade
ORDER BY grade ASC;


-- Q7: Performance Comparison Between Mid-Term and End-Term Examinations Using LAG()
-- Uses: Window Function LAG(), JOIN, CASE, ORDER BY
WITH ExamProgression AS (
    SELECT
        m.student_id,
        s.student_name,
        sub.subject_name,
        m.exam_type,
        m.exam_date,
        m.marks_obtained,
        LAG(m.marks_obtained) OVER (
            PARTITION BY m.student_id, m.subject_id
            ORDER BY m.exam_date ASC
        ) AS previous_exam_marks
    FROM Marks m
    JOIN Students s ON m.student_id = s.student_id
    JOIN Subjects sub ON m.subject_id = sub.subject_id
)
SELECT
    student_id,
    student_name,
    subject_name,
    exam_type,
    previous_exam_marks AS mid_term_marks,
    marks_obtained AS end_term_marks,
    (marks_obtained - previous_exam_marks) AS score_change,
    CASE
        WHEN marks_obtained > previous_exam_marks THEN 'Improved'
        WHEN marks_obtained < previous_exam_marks THEN 'Declined'
        ELSE 'Unchanged'
    END AS progression_status
FROM ExamProgression
WHERE previous_exam_marks IS NOT NULL
ORDER BY score_change DESC, student_id ASC;


-- Q8 (Bonus Aggregate Summary): Exam-wise & Class-wise Average Performance Summary
-- Uses: JOIN, GROUP BY, AVG, SUM, CASE
SELECT
    s.class,
    m.exam_type,
    COUNT(m.marks_id) AS total_records,
    ROUND(AVG(m.marks_obtained), 2) AS avg_marks,
    ROUND(
        SUM(CASE WHEN m.marks_obtained >= sub.passing_marks THEN 1 ELSE 0 END) * 100.0 / COUNT(m.marks_id),
        2
    ) AS pass_rate_pct
FROM Students s
JOIN Marks m ON s.student_id = m.student_id
JOIN Subjects sub ON m.subject_id = sub.subject_id
GROUP BY s.class, m.exam_type
ORDER BY s.class, m.exam_type;
