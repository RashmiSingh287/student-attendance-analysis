-- =============================================================================
-- grade_procedure.sql
-- Oracle PL/SQL Implementation for Student Grade Calculation
-- Includes:
--   1. Configurable Grade_Scale table (default A/B/C/D/E/F thresholds)
--   2. Grade_Audit_Results table to persist calculated grades
--   3. Stored Procedure: calculate_student_grade (handles NULL & invalid marks)
--   4. Anonymous PL/SQL test block for the 20-student verification dataset +
--      edge-case tests (NULL, negative, > maximum_marks)
-- =============================================================================

-- 1. Configurable Grade Criteria Table
CREATE TABLE Grade_Scale (
    grade_letter    CHAR(1)      PRIMARY KEY,
    min_percentage  NUMBER(5,2)  NOT NULL,
    max_percentage  NUMBER(5,2)  NOT NULL,
    result_status   VARCHAR2(10) NOT NULL
);

INSERT INTO Grade_Scale VALUES ('A', 90.00, 100.00, 'PASS');
INSERT INTO Grade_Scale VALUES ('B', 80.00,  89.99, 'PASS');
INSERT INTO Grade_Scale VALUES ('C', 70.00,  79.99, 'PASS');
INSERT INTO Grade_Scale VALUES ('D', 60.00,  69.99, 'PASS');
INSERT INTO Grade_Scale VALUES ('E', 40.00,  59.99, 'PASS');
INSERT INTO Grade_Scale VALUES ('F',  0.00,  39.99, 'FAIL');
COMMIT;

-- 2. Output Table to Store Calculated Student Grades
CREATE TABLE Grade_Audit_Results (
    audit_id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    student_id      VARCHAR2(10)  NOT NULL,
    subject_id      VARCHAR2(10)  NOT NULL,
    marks_obtained  NUMBER(6,2),
    maximum_marks   NUMBER(6,2),
    percentage      NUMBER(6,2),
    grade_letter    VARCHAR2(10),
    result_status   VARCHAR2(20),
    remarks         VARCHAR2(150),
    processed_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Stored Procedure: calculate_student_grade
CREATE OR REPLACE PROCEDURE calculate_student_grade (
    p_student_id      IN  VARCHAR2,
    p_subject_id      IN  VARCHAR2,
    p_marks_obtained  IN  NUMBER,
    p_maximum_marks   IN  NUMBER DEFAULT 100,
    p_passing_pct     IN  NUMBER DEFAULT 40,
    p_percentage      OUT NUMBER,
    p_grade           OUT VARCHAR2,
    p_status          OUT VARCHAR2
) AS
    v_pct      NUMBER(6,2);
    v_grade    VARCHAR2(10);
    v_status   VARCHAR2(20);
    v_remarks  VARCHAR2(150);
BEGIN
    -- Handle NULL inputs gracefully
    IF p_marks_obtained IS NULL OR p_maximum_marks IS NULL THEN
        p_percentage := NULL;
        p_grade      := 'INVALID';
        p_status     := 'ERROR';
        v_remarks    := 'Rejected: NULL marks_obtained or maximum_marks.';

        INSERT INTO Grade_Audit_Results (
            student_id, subject_id, marks_obtained, maximum_marks,
            percentage, grade_letter, result_status, remarks
        ) VALUES (
            NVL(p_student_id, 'UNKNOWN'), NVL(p_subject_id, 'UNKNOWN'),
            p_marks_obtained, p_maximum_marks, NULL, p_grade, p_status, v_remarks
        );
        RETURN;
    END IF;

    -- Handle invalid numeric ranges
    IF p_maximum_marks <= 0 OR p_marks_obtained < 0 OR p_marks_obtained > p_maximum_marks THEN
        p_percentage := NULL;
        p_grade      := 'INVALID';
        p_status     := 'ERROR';
        v_remarks    := 'Rejected: Out-of-range marks or non-positive maximum_marks.';

        INSERT INTO Grade_Audit_Results (
            student_id, subject_id, marks_obtained, maximum_marks,
            percentage, grade_letter, result_status, remarks
        ) VALUES (
            p_student_id, p_subject_id, p_marks_obtained, p_maximum_marks,
            NULL, p_grade, p_status, v_remarks
        );
        RETURN;
    END IF;

    -- Calculate percentage rounded to 2 decimal places
    v_pct := ROUND((p_marks_obtained / p_maximum_marks) * 100, 2);

    -- Look up configurable grade scale (with fallback to default thresholds)
    BEGIN
        SELECT grade_letter
        INTO v_grade
        FROM Grade_Scale
        WHERE v_pct BETWEEN min_percentage AND max_percentage;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            IF v_pct >= 90 THEN
                v_grade := 'A';
            ELSIF v_pct >= 80 THEN
                v_grade := 'B';
            ELSIF v_pct >= 70 THEN
                v_grade := 'C';
            ELSIF v_pct >= 60 THEN
                v_grade := 'D';
            ELSIF v_pct >= p_passing_pct THEN
                v_grade := 'E';
            ELSE
                v_grade := 'F';
            END IF;
    END;

    -- Determine PASS / FAIL status using configurable passing percentage
    IF v_pct >= p_passing_pct THEN
        v_status := 'PASS';
    ELSE
        v_status := 'FAIL';
    END IF;

    p_percentage := v_pct;
    p_grade      := v_grade;
    p_status     := v_status;
    v_remarks    := 'Calculated successfully.';

    -- Store calculated result
    INSERT INTO Grade_Audit_Results (
        student_id, subject_id, marks_obtained, maximum_marks,
        percentage, grade_letter, result_status, remarks
    ) VALUES (
        p_student_id, p_subject_id, p_marks_obtained, p_maximum_marks,
        p_percentage, p_grade, p_status, v_remarks
    );

EXCEPTION
    WHEN OTHERS THEN
        p_percentage := NULL;
        p_grade      := 'ERROR';
        p_status     := 'ERROR';
        DBMS_OUTPUT.PUT_LINE('Unexpected error for ' || p_student_id || ': ' || SQLERRM);
END calculate_student_grade;
/

-- 4. Anonymous PL/SQL Verification Block (20-Student Cohort + Edge Cases)
SET SERVEROUTPUT ON;
DECLARE
    v_pct    NUMBER;
    v_grade  VARCHAR2(10);
    v_status VARCHAR2(20);

    CURSOR c_ver IS
        SELECT student_id, subject_id, marks_obtained, maximum_marks
        FROM Verification_20_Students
        ORDER BY student_id;
BEGIN
    DBMS_OUTPUT.PUT_LINE('--- 20-Student PL/SQL Grade Verification ---');
    FOR rec IN c_ver LOOP
        calculate_student_grade(
            p_student_id     => rec.student_id,
            p_subject_id     => rec.subject_id,
            p_marks_obtained => rec.marks_obtained,
            p_maximum_marks  => rec.maximum_marks,
            p_passing_pct    => 40,
            p_percentage     => v_pct,
            p_grade          => v_grade,
            p_status         => v_status
        );
        DBMS_OUTPUT.PUT_LINE(
            rec.student_id || ' | Marks: ' || rec.marks_obtained ||
            ' | Pct: ' || v_pct || '% | Grade: ' || v_grade || ' | ' || v_status
        );
    END LOOP;

    -- Edge case tests: NULL, negative marks, marks > maximum_marks
    calculate_student_grade('TEST_NULL', 'SUB101', NULL, 100, 40, v_pct, v_grade, v_status);
    DBMS_OUTPUT.PUT_LINE('TEST_NULL -> Grade: ' || v_grade || ' | Status: ' || v_status);

    calculate_student_grade('TEST_NEG', 'SUB101', -5, 100, 40, v_pct, v_grade, v_status);
    DBMS_OUTPUT.PUT_LINE('TEST_NEG  -> Grade: ' || v_grade || ' | Status: ' || v_status);

    calculate_student_grade('TEST_OVER', 'SUB101', 105, 100, 40, v_pct, v_grade, v_status);
    DBMS_OUTPUT.PUT_LINE('TEST_OVER -> Grade: ' || v_grade || ' | Status: ' || v_status);

    COMMIT;
END;
/
