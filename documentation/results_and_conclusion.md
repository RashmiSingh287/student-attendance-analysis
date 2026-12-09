# Results, Findings, Conclusion, and Future Scope

## 1. Key Results and Findings

Based on the cleaned academic dataset of **250 students**, **6 subjects**, **3,000 exam mark records**, and **3,000 attendance records**:

1. **Overall Academic Performance:**
   - Overall average marks across all examinations: **60.45 / 100**.
   - **222 students (88.8%)** passed (`>= 40%` overall average), while **28 students (11.2%)** failed (`< 40%` overall average).
   - Exam-level progression shows improvement from **Mid-Term (57.67 avg, 83.87% pass)** to **End-Term (63.23 avg, 90.20% pass)** across all three branches.
   - Branch-wise averages: **B.Tech Data Science** leads (**61.73 avg, 92.5% pass**), followed by **B.Tech CSE** (**59.97 avg, 86.11% pass**) and **B.Tech AI & ML** (**59.63 avg, 88.71% pass**).

2. **Attendance and Performance Relationship:**
   - Overall weighted attendance across the cohort is **77.26%**.
   - **93 students (37.2%)** fell below the mandatory **75%** attendance threshold.
   - All **93 students requiring academic attention** (`< 40%` marks OR `< 75%` attendance) include the 28 overall failing students.
   - Statistical testing reveals a **strong positive correlation** between student attendance percentage and average marks (**Pearson `r = 0.7842`**, **`p = 2.59e-53`**).

3. **Subject Difficulty Analysis:**
   - Lowest performing subjects: **Probability & Statistics (`MA201`)** with **52.39** average marks (**77.0%** pass rate) and **Discrete Mathematics (`MA202`)** with **54.91** average marks (**82.4%** pass rate).
   - Highest performing subjects: **Python for Data Science (`DA201`)** at **66.05** (**92.6%** pass rate) and **Database Management Systems (`CS202`)** at **64.77** (**91.4%** pass rate).

4. **Grade Distribution (Student Overall):**
   - **Grade A (90–100%):** 8 students (3.2%)
   - **Grade B (80–89%):** 18 students (7.2%)
   - **Grade C (70–79%):** 46 students (18.4%)
   - **Grade D (60–69%):** 58 students (23.2%)
   - **Grade E (40–59%):** 92 students (36.8%)
   - **Grade F (<40%):** 28 students (11.2%)

---

## 2. Conclusion
This project successfully bridges the gap between fragmented attendance registers and examination records by delivering an integrated, reproducible analytics pipeline. Python automated the detection and isolation of 61 corrupted raw records (`8` student, `28` marks, `25` attendance) plus `46` text standardization fixes; SQL/PLSQL structured relational storage and automated grading logic; Excel independently verified all KPIs and 20/20 boundary grades; and Power BI delivered an interactive executive dashboard. The findings confirm that attendance below 75% is a reliable early indicator of academic failure, and mathematical core courses require focused remedial support.

---

## 3. Future Scope
1. **Predictive Early-Warning ML Model:** Train a classification model (e.g., Logistic Regression or Random Forest) using Mid-Term marks and early-semester attendance to predict End-Term failure risk before final exams.
2. **Automated ERP/LMS Integration:** Connect the pipeline directly to live university PostgreSQL/Oracle ERP databases with scheduled Power BI Gateway refreshes.
3. **Automated Email/SMS Alerts:** Trigger weekly mentor alerts whenever a student's rolling attendance drops below 78%.
4. **Faculty & Assignment Granularity:** Incorporate lab evaluations, quiz scores, and faculty-section comparisons for deeper root-cause analysis.
