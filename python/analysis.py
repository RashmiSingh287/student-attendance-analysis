"""
analysis.py
-----------
Performs Exploratory Data Analysis (EDA) on the cleaned academic datasets,
calculates all 12 core KPIs, evaluates statistical correlation between
attendance and marks, exports reports/kpis.json, and generates publication-ready
visualizations in reports/charts/.
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["axes.titlesize"] = 13
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["axes.labelsize"] = 11


def assign_grade(score: float) -> str:
    """Assign letter grade A-F based on percentage score."""
    if pd.isna(score):
        return "INVALID"
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    if score >= 40:
        return "E"
    return "F"


def load_clean_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load cleaned CSV tables from data/clean/."""
    students = pd.read_csv(CLEAN_DIR / "students.csv")
    subjects = pd.read_csv(CLEAN_DIR / "subjects.csv")
    marks = pd.read_csv(CLEAN_DIR / "marks.csv")
    attendance = pd.read_csv(CLEAN_DIR / "attendance.csv")
    verification = pd.read_csv(CLEAN_DIR / "verification_20_students.csv")
    return students, subjects, marks, attendance, verification


def build_student_summary(
    students: pd.DataFrame,
    marks: pd.DataFrame,
    attendance: pd.DataFrame,
) -> pd.DataFrame:
    """Aggregate student-level average marks, attendance %, grades, and risk flags."""
    marks["percentage"] = (marks["marks_obtained"] / marks["maximum_marks"]) * 100.0

    stu_marks = (
        marks.groupby("student_id", as_index=False)
        .agg(
            avg_marks=("marks_obtained", "mean"),
            avg_percentage=("percentage", "mean"),
            exams_taken=("marks_id", "count"),
        )
    )
    stu_att = (
        attendance.groupby("student_id", as_index=False)
        .agg(
            attended_classes=("attended_classes", "sum"),
            total_classes=("total_classes", "sum"),
        )
    )
    stu_att["attendance_pct"] = (stu_att["attended_classes"] / stu_att["total_classes"]) * 100.0

    summary = students.merge(stu_marks, on="student_id", how="left").merge(stu_att, on="student_id", how="left")
    summary["avg_marks"] = summary["avg_marks"].round(2)
    summary["avg_percentage"] = summary["avg_percentage"].round(2)
    summary["attendance_pct"] = summary["attendance_pct"].round(2)
    summary["grade"] = summary["avg_percentage"].apply(assign_grade)
    summary["result_status"] = np.where(summary["avg_percentage"] >= 40.0, "PASS", "FAIL")
    summary["low_attendance"] = summary["attendance_pct"] < 75.0
    summary["requires_attention"] = (summary["avg_percentage"] < 40.0) | (summary["attendance_pct"] < 75.0)
    return summary


def compute_kpis(
    students: pd.DataFrame,
    subjects: pd.DataFrame,
    marks: pd.DataFrame,
    attendance: pd.DataFrame,
    stu_summary: pd.DataFrame,
) -> dict:
    """Calculate all 12 core KPIs plus breakdowns and correlation metrics."""
    total_students = int(students["student_id"].nunique())
    total_subjects = int(subjects["subject_id"].nunique())

    avg_marks = round(float(marks["marks_obtained"].mean()), 2)
    avg_attendance = round(
        float(attendance["attended_classes"].sum() * 100.0 / attendance["total_classes"].sum()), 2
    )

    students_passed = int((stu_summary["result_status"] == "PASS").sum())
    students_failed = int((stu_summary["result_status"] == "FAIL").sum())
    overall_pass_pct = round(students_passed * 100.0 / total_students, 2)
    overall_fail_pct = round(students_failed * 100.0 / total_students, 2)

    students_below_75 = int(stu_summary["low_attendance"].sum())
    students_req_attention = int(stu_summary["requires_attention"].sum())

    # Subject-wise stats
    marks_sub = marks.merge(subjects[["subject_id", "subject_name", "subject_code", "passing_marks"]], on="subject_id")
    marks_sub["passed_exam"] = marks_sub["marks_obtained"] >= marks_sub["passing_marks"]
    sub_stats = (
        marks_sub.groupby(["subject_id", "subject_code", "subject_name"], as_index=False)
        .agg(
            avg_marks=("marks_obtained", "mean"),
            pass_percentage=("passed_exam", lambda s: s.mean() * 100.0),
            min_marks=("marks_obtained", "min"),
            max_marks=("marks_obtained", "max"),
        )
        .sort_values("avg_marks")
    )
    subject_wise_avg = {
        row["subject_name"]: round(float(row["avg_marks"]), 2)
        for _, row in sub_stats.iterrows()
    }
    subject_wise_pass_pct = {
        row["subject_name"]: round(float(row["pass_percentage"]), 2)
        for _, row in sub_stats.iterrows()
    }

    # Grade distribution (A-F across students)
    grade_order = ["A", "B", "C", "D", "E", "F"]
    grade_counts = stu_summary["grade"].value_counts().reindex(grade_order, fill_value=0)
    grade_distribution = {g: int(grade_counts[g]) for g in grade_order}

    # Class-wise summary
    class_summary = {}
    for cls, grp in stu_summary.groupby("class"):
        class_summary[cls] = {
            "students": int(len(grp)),
            "avg_marks": round(float(grp["avg_marks"].mean()), 2),
            "avg_attendance_pct": round(float(grp["attended_classes"].sum() * 100.0 / grp["total_classes"].sum()), 2),
            "pass_percentage": round(float((grp["result_status"] == "PASS").mean() * 100.0), 2),
        }

    # Exam-type summary
    exam_summary = {}
    for ex, grp in marks_sub.groupby("exam_type"):
        exam_summary[ex] = {
            "records": int(len(grp)),
            "avg_marks": round(float(grp["marks_obtained"].mean()), 2),
            "pass_percentage": round(float(grp["passed_exam"].mean() * 100.0), 2),
        }

    # Pearson correlation between student attendance % and average marks
    r_val, p_val = stats.pearsonr(stu_summary["attendance_pct"], stu_summary["avg_marks"])

    # Exam-record level pass rate as supplemental reference
    exam_level_pass_pct = round(float(marks_sub["passed_exam"].mean() * 100.0), 2)

    kpis = {
        "total_students": total_students,
        "total_subjects": total_subjects,
        "total_marks_records": int(len(marks)),
        "total_attendance_records": int(len(attendance)),
        "average_marks": avg_marks,
        "overall_pass_percentage": overall_pass_pct,
        "overall_fail_percentage": overall_fail_pct,
        "average_attendance_percentage": avg_attendance,
        "students_passed": students_passed,
        "students_failed": students_failed,
        "students_below_75_attendance": students_below_75,
        "students_requiring_academic_attention": students_req_attention,
        "exam_record_pass_percentage": exam_level_pass_pct,
        "attendance_marks_pearson_r": round(float(r_val), 4),
        "attendance_marks_p_value": float(f"{p_val:.4e}"),
        "subject_wise_average_marks": subject_wise_avg,
        "subject_wise_pass_percentage": subject_wise_pass_pct,
        "grade_distribution": grade_distribution,
        "class_wise_summary": class_summary,
        "exam_type_summary": exam_summary,
    }
    return kpis


def generate_charts(
    stu_summary: pd.DataFrame,
    marks: pd.DataFrame,
    subjects: pd.DataFrame,
    kpis: dict,
) -> None:
    """Create and save 6 analytical visualizations in reports/charts/."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Student Performance Distribution
    fig, ax = plt.subplots(figsize=(9, 5.2))
    sns.histplot(stu_summary["avg_marks"], bins=20, kde=True, color="#1F4E78", edgecolor="white", ax=ax)
    ax.axvline(40, color="#DC2626", linestyle="--", linewidth=2, label="Passing Threshold (40%)")
    ax.axvline(stu_summary["avg_marks"].mean(), color="#059669", linestyle="-.", linewidth=2,
               label=f"Mean Marks ({stu_summary['avg_marks'].mean():.2f})")
    ax.set_title("1. Student Overall Average Marks Distribution (n = 250)")
    ax.set_xlabel("Overall Average Marks (out of 100)")
    ax.set_ylabel("Number of Students")
    ax.legend()
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "01_student_performance_distribution.png")
    plt.close(fig)

    # 2. Subject-wise Average Marks
    marks_sub = marks.merge(subjects[["subject_id", "subject_name"]], on="subject_id")
    sub_avg = (
        marks_sub.groupby("subject_name", as_index=False)["marks_obtained"]
        .mean()
        .sort_values("marks_obtained", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    colors = ["#DC2626" if m < 55 else ("#D97706" if m < 63 else "#1F4E78") for m in sub_avg["marks_obtained"]]
    bars = ax.barh(sub_avg["subject_name"], sub_avg["marks_obtained"], color=colors, edgecolor="#1E293B", height=0.6)
    ax.axvline(40, color="#991B1B", linestyle="--", linewidth=1.6, label="Passing Marks (40)")
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.8, bar.get_y() + bar.get_height() / 2, f"{w:.2f}", va="center", fontsize=10, fontweight="bold")
    ax.set_xlim(0, 82)
    ax.set_title("2. Subject-Wise Average Marks (Lowest to Highest)")
    ax.set_xlabel("Average Marks (out of 100)")
    ax.set_ylabel("Subject")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "02_subject_wise_average_marks.png")
    plt.close(fig)

    # 3. Attendance Percentage Distribution
    fig, ax = plt.subplots(figsize=(9, 5.2))
    sns.histplot(stu_summary["attendance_pct"], bins=20, kde=True, color="#0F766E", edgecolor="white", ax=ax)
    ax.axvline(75, color="#DC2626", linestyle="--", linewidth=2, label="Mandatory 75% Attendance Cutoff")
    ax.axvline(kpis["average_attendance_percentage"], color="#1D4ED8", linestyle="-.", linewidth=2,
               label=f"Overall Avg ({kpis['average_attendance_percentage']:.2f}%)")
    ax.set_title("3. Student Attendance Percentage Distribution")
    ax.set_xlabel("Attendance Percentage (%)")
    ax.set_ylabel("Number of Students")
    ax.legend()
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "03_attendance_percentage_distribution.png")
    plt.close(fig)

    # 4. Attendance vs Marks Scatter Plot
    fig, ax = plt.subplots(figsize=(9.2, 5.5))
    palette_map = {"PASS": "#1F4E78", "FAIL": "#DC2626"}
    sns.scatterplot(
        data=stu_summary, x="attendance_pct", y="avg_marks",
        hue="result_status", palette=palette_map, s=65, alpha=0.82, ax=ax
    )
    sns.regplot(
        data=stu_summary, x="attendance_pct", y="avg_marks",
        scatter=False, color="#0F766E", line_kws={"linewidth": 2.2, "label": "Trend Line"}, ax=ax
    )
    ax.axvline(75, color="#F59E0B", linestyle="--", linewidth=1.6, label="75% Attendance Cutoff")
    ax.axhline(40, color="#EF4444", linestyle=":", linewidth=1.6, label="40% Passing Cutoff")
    r_val = kpis["attendance_marks_pearson_r"]
    ax.set_title(f"4. Attendance Percentage vs. Average Marks (Pearson r = {r_val:.3f})")
    ax.set_xlabel("Student Attendance (%)")
    ax.set_ylabel("Student Average Marks")
    ax.legend(title="Result / Thresholds", loc="upper left")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "04_attendance_vs_marks_scatter.png")
    plt.close(fig)

    # 5. Grade Distribution
    grade_order = ["A", "B", "C", "D", "E", "F"]
    counts = [kpis["grade_distribution"][g] for g in grade_order]
    grade_colors = ["#15803D", "#2563EB", "#0D9488", "#D97706", "#EA580C", "#DC2626"]
    fig, ax = plt.subplots(figsize=(8.8, 5.0))
    bars = ax.bar(grade_order, counts, color=grade_colors, edgecolor="#1E293B", width=0.6)
    total = sum(counts)
    for bar, cnt in zip(bars, counts):
        pct = cnt * 100.0 / total
        ax.text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
            f"{cnt}\n({pct:.1f}%)", ha="center", va="bottom", fontsize=9.5, fontweight="bold"
        )
    ax.set_ylim(0, max(counts) + 18)
    ax.set_title("5. Student Overall Grade Distribution (A to F)")
    ax.set_xlabel("Letter Grade (A: 90-100 | B: 80-89 | C: 70-79 | D: 60-69 | E: 40-59 | F: <40)")
    ax.set_ylabel("Number of Students")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "05_grade_distribution.png")
    plt.close(fig)

    # 6. Class-wise & Exam-wise Comparison
    stu_cls = stu_summary[["student_id", "class"]]
    cls_exam = (
        marks.merge(stu_cls, on="student_id")
        .groupby(["class", "exam_type"], as_index=False)["marks_obtained"]
        .mean()
    )
    fig, ax = plt.subplots(figsize=(9, 5.0))
    sns.barplot(
        data=cls_exam, x="class", y="marks_obtained", hue="exam_type",
        hue_order=["Mid-Term", "End-Term"], palette=["#64748B", "#1F4E78"], ax=ax
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f", padding=3, fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 80)
    ax.set_title("6. Class-Wise Mid-Term vs. End-Term Average Marks")
    ax.set_xlabel("Academic Program / Class")
    ax.set_ylabel("Average Marks")
    ax.legend(title="Exam Type")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "06_class_and_exam_comparison.png")
    plt.close(fig)


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    students, subjects, marks, attendance, verification = load_clean_data()
    stu_summary = build_student_summary(students, marks, attendance)
    kpis = compute_kpis(students, subjects, marks, attendance, stu_summary)

    with open(REPORTS_DIR / "kpis.json", "w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=2)

    generate_charts(stu_summary, marks, subjects, kpis)

    # Also compute verification grades in Python for downstream comparison
    ver = verification.copy()
    ver["percentage"] = (ver["marks_obtained"] / ver["maximum_marks"]) * 100.0
    ver["python_grade"] = ver["percentage"].apply(assign_grade)
    ver["python_status"] = np.where(ver["percentage"] >= 40.0, "PASS", "FAIL")
    ver.to_csv(REPORTS_DIR / "verification_python_grades.csv", index=False)

    print("Python analysis completed successfully.")
    print(json.dumps(kpis, indent=2))


if __name__ == "__main__":
    main()
