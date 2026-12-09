-- =============================================================================
-- schema.sql
-- Normalized Relational Database Schema & Star Schema Views
-- Section A: SQLite-Executable DDL (for local testing and verification)
-- Section B: Oracle 19c+ Compatible DDL (inside comment block below)
-- =============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Marks;
DROP TABLE IF EXISTS Attendance;
DROP TABLE IF EXISTS Students;
DROP TABLE IF EXISTS Subjects;
DROP TABLE IF EXISTS Verification_20_Students;

-- 1. Dimension Table: Students (3NF)
CREATE TABLE Students (
    student_id      VARCHAR(10)  PRIMARY KEY,
    student_name    VARCHAR(100) NOT NULL,
    class           VARCHAR(50)  NOT NULL,
    section         CHAR(1)      NOT NULL CHECK (section IN ('A', 'B', 'C')),
    semester        VARCHAR(10)  NOT NULL CHECK (semester IN ('Sem 3', 'Sem 4')),
    enrollment_date DATE         NOT NULL
);

-- 2. Dimension Table: Subjects (3NF)
CREATE TABLE Subjects (
    subject_id      VARCHAR(10)  PRIMARY KEY,
    subject_name    VARCHAR(100) NOT NULL,
    subject_code    VARCHAR(15)  NOT NULL UNIQUE,
    maximum_marks   INTEGER      NOT NULL CHECK (maximum_marks > 0),
    passing_marks   INTEGER      NOT NULL CHECK (passing_marks > 0 AND passing_marks <= maximum_marks)
);

-- 3. Fact Table: Marks
CREATE TABLE Marks (
    marks_id        VARCHAR(12)  PRIMARY KEY,
    student_id      VARCHAR(10)  NOT NULL,
    subject_id      VARCHAR(10)  NOT NULL,
    exam_type       VARCHAR(20)  NOT NULL CHECK (exam_type IN ('Mid-Term', 'End-Term')),
    marks_obtained  INTEGER      NOT NULL CHECK (marks_obtained >= 0),
    maximum_marks   INTEGER      NOT NULL CHECK (maximum_marks > 0),
    exam_date       DATE         NOT NULL,
    CHECK (marks_obtained <= maximum_marks),
    FOREIGN KEY (student_id) REFERENCES Students(student_id),
    FOREIGN KEY (subject_id) REFERENCES Subjects(subject_id)
);

-- 4. Fact Table: Attendance
CREATE TABLE Attendance (
    attendance_id    VARCHAR(12) PRIMARY KEY,
    student_id       VARCHAR(10) NOT NULL,
    subject_id       VARCHAR(10) NOT NULL,
    total_classes    INTEGER     NOT NULL CHECK (total_classes > 0),
    attended_classes INTEGER     NOT NULL CHECK (attended_classes >= 0 AND attended_classes <= total_classes),
    attendance_date  DATE        NOT NULL,
    FOREIGN KEY (student_id) REFERENCES Students(student_id),
    FOREIGN KEY (subject_id) REFERENCES Subjects(subject_id)
);

-- 5. Verification Cohort Table (20 Students)
CREATE TABLE Verification_20_Students (
    student_id       VARCHAR(10)  PRIMARY KEY,
    student_name     VARCHAR(100) NOT NULL,
    subject_id       VARCHAR(10)  NOT NULL,
    subject_name     VARCHAR(100) NOT NULL,
    exam_type        VARCHAR(20)  NOT NULL,
    marks_obtained   INTEGER      NOT NULL CHECK (marks_obtained >= 0 AND marks_obtained <= maximum_marks),
    maximum_marks    INTEGER      NOT NULL CHECK (maximum_marks > 0),
    attended_classes INTEGER      NOT NULL CHECK (attended_classes >= 0 AND attended_classes <= total_classes),
    total_classes    INTEGER      NOT NULL CHECK (total_classes > 0)
);

-- Analytical Indexes for Query Performance
CREATE INDEX idx_marks_student      ON Marks(student_id);
CREATE INDEX idx_marks_subject      ON Marks(subject_id);
CREATE INDEX idx_attendance_student ON Attendance(student_id);
CREATE INDEX idx_attendance_subject ON Attendance(subject_id);

-- Star Schema Analytical View (Integrated Student Fact View)
DROP VIEW IF EXISTS vw_student_academic_summary;
CREATE VIEW vw_student_academic_summary AS
SELECT
    st.student_id,
    st.student_name,
    st.class,
    st.section,
    st.semester,
    ROUND(AVG(m.marks_obtained * 100.0 / m.maximum_marks), 2) AS avg_marks_pct,
    ROUND(SUM(a.attended_classes) * 100.0 / SUM(a.total_classes), 2) AS avg_attendance_pct
FROM Students st
LEFT JOIN Marks m      ON st.student_id = m.student_id
LEFT JOIN Attendance a ON st.student_id = a.student_id AND m.subject_id = a.subject_id
GROUP BY st.student_id, st.student_name, st.class, st.section, st.semester;


/* ============================================================================
   SECTION B: ORACLE-COMPATIBLE DDL (Oracle 19c / 21c)
   Run this block in Oracle SQL*Plus or Oracle SQL Developer.
   ============================================================================

CREATE TABLE Students (
    student_id      VARCHAR2(10)  CONSTRAINT pk_students PRIMARY KEY,
    student_name    VARCHAR2(100) NOT NULL,
    class           VARCHAR2(50)  NOT NULL,
    section         CHAR(1)       NOT NULL CONSTRAINT chk_stu_section CHECK (section IN ('A', 'B', 'C')),
    semester        VARCHAR2(10)  NOT NULL CONSTRAINT chk_stu_sem CHECK (semester IN ('Sem 3', 'Sem 4')),
    enrollment_date DATE          NOT NULL
);

CREATE TABLE Subjects (
    subject_id      VARCHAR2(10)  CONSTRAINT pk_subjects PRIMARY KEY,
    subject_name    VARCHAR2(100) NOT NULL,
    subject_code    VARCHAR2(15)  NOT NULL CONSTRAINT uq_subject_code UNIQUE,
    maximum_marks   NUMBER(5)     NOT NULL CONSTRAINT chk_sub_max CHECK (maximum_marks > 0),
    passing_marks   NUMBER(5)     NOT NULL CONSTRAINT chk_sub_pass CHECK (passing_marks > 0)
);

CREATE TABLE Marks (
    marks_id        VARCHAR2(12)  CONSTRAINT pk_marks PRIMARY KEY,
    student_id      VARCHAR2(10)  NOT NULL CONSTRAINT fk_marks_student REFERENCES Students(student_id),
    subject_id      VARCHAR2(10)  NOT NULL CONSTRAINT fk_marks_subject REFERENCES Subjects(subject_id),
    exam_type       VARCHAR2(20)  NOT NULL CONSTRAINT chk_exam_type CHECK (exam_type IN ('Mid-Term', 'End-Term')),
    marks_obtained  NUMBER(5,2)   NOT NULL CONSTRAINT chk_marks_min CHECK (marks_obtained >= 0),
    maximum_marks   NUMBER(5,2)   NOT NULL CONSTRAINT chk_marks_max CHECK (maximum_marks > 0),
    exam_date       DATE          NOT NULL,
    CONSTRAINT chk_marks_range CHECK (marks_obtained <= maximum_marks)
);

CREATE TABLE Attendance (
    attendance_id    VARCHAR2(12) CONSTRAINT pk_attendance PRIMARY KEY,
    student_id       VARCHAR2(10) NOT NULL CONSTRAINT fk_att_student REFERENCES Students(student_id),
    subject_id       VARCHAR2(10) NOT NULL CONSTRAINT fk_att_subject REFERENCES Subjects(subject_id),
    total_classes    NUMBER(5)    NOT NULL CONSTRAINT chk_att_total CHECK (total_classes > 0),
    attended_classes NUMBER(5)    NOT NULL CONSTRAINT chk_att_attended CHECK (attended_classes >= 0),
    attendance_date  DATE         NOT NULL,
    CONSTRAINT chk_att_range CHECK (attended_classes <= total_classes)
);

CREATE INDEX idx_ora_marks_stu ON Marks(student_id);
CREATE INDEX idx_ora_marks_sub ON Marks(subject_id);
CREATE INDEX idx_ora_att_stu   ON Attendance(student_id);
CREATE INDEX idx_ora_att_sub   ON Attendance(subject_id);

============================================================================ */
