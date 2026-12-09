"""
streamlit_app.py
----------------
Interactive web dashboard for Student Performance and Attendance Analysis.
Run with:
    streamlit run app/streamlit_app.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Student Performance & Attendance Dashboard",
    page_icon="🎓",
    layout="wide",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"


@st.cache_data
def load_data():
    students = pd.read_csv(CLEAN_DIR / "students.csv")
    subjects = pd.read_csv(CLEAN_DIR / "subjects.csv")
    marks = pd.read_csv(CLEAN_DIR / "marks.csv")
    attendance = pd.read_csv(CLEAN_DIR / "attendance.csv")
    return students, subjects, marks, attendance


def assign_grade(score: float) -> str:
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


students, subjects, marks, attendance = load_data()

st.title("🎓 Student Performance and Attendance Dashboard")
st.caption("Interactive Academic Analytics — B.Tech Data Analytics Project")

# Sidebar Filters
st.sidebar.header("Filters")
selected_classes = st.sidebar.multiselect("Class", sorted(students["class"].unique()), default=sorted(students["class"].unique()))
selected_sections = st.sidebar.multiselect("Section", sorted(students["section"].unique()), default=sorted(students["section"].unique()))
selected_semesters = st.sidebar.multiselect("Semester", sorted(students["semester"].unique()), default=sorted(students["semester"].unique()))
selected_subjects = st.sidebar.multiselect("Subject", sorted(subjects["subject_name"].unique()), default=sorted(subjects["subject_name"].unique()))
selected_exams = st.sidebar.multiselect("Exam Type", sorted(marks["exam_type"].unique()), default=sorted(marks["exam_type"].unique()))

f_students = students[
    students["class"].isin(selected_classes)
    & students["section"].isin(selected_sections)
    & students["semester"].isin(selected_semesters)
]
f_subjects = subjects[subjects["subject_name"].isin(selected_subjects)]

f_marks = marks[
    marks["student_id"].isin(f_students["student_id"])
    & marks["subject_id"].isin(f_subjects["subject_id"])
    & marks["exam_type"].isin(selected_exams)
].merge(f_subjects[["subject_id", "subject_name", "passing_marks"]], on="subject_id")

f_att = attendance[
    attendance["student_id"].isin(f_students["student_id"])
    & attendance["subject_id"].isin(f_subjects["subject_id"])
]

if f_students.empty or f_marks.empty or f_att.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

stu_m = f_marks.groupby("student_id", as_index=False).agg(avg_marks=("marks_obtained", "mean"))
stu_a = f_att.groupby("student_id", as_index=False).agg(attended=("attended_classes", "sum"), total=("total_classes", "sum"))
stu_a["attendance_pct"] = stu_a["attended"] * 100.0 / stu_a["total"]

stu_summary = f_students.merge(stu_m, on="student_id").merge(stu_a, on="student_id")
stu_summary["avg_marks"] = stu_summary["avg_marks"].round(2)
stu_summary["attendance_pct"] = stu_summary["attendance_pct"].round(2)
stu_summary["grade"] = stu_summary["avg_marks"].apply(assign_grade)
stu_summary["status"] = np.where(stu_summary["avg_marks"] >= 40.0, "PASS", "FAIL")
stu_summary["attention_flag"] = np.where(
    (stu_summary["avg_marks"] < 40.0) | (stu_summary["attendance_pct"] < 75.0),
    "Requires Attention",
    "On Track",
)

# KPI Cards
total_students = len(stu_summary)
avg_marks = round(float(f_marks["marks_obtained"].mean()), 2)
pass_pct = round(float((stu_summary["status"] == "PASS").mean() * 100), 1)
avg_att = round(float(f_att["attended_classes"].sum() * 100.0 / f_att["total_classes"].sum()), 1)
low_att_cnt = int((stu_summary["attendance_pct"] < 75.0).sum())
attn_cnt = int((stu_summary["attention_flag"] == "Requires Attention").sum())

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Students", total_students)
c2.metric("Average Marks", f"{avg_marks:.2f}")
c3.metric("Pass Percentage", f"{pass_pct:.1f}%")
c4.metric("Avg Attendance", f"{avg_att:.1f}%")
c5.metric("Below 75% Att.", low_att_cnt)
c6.metric("Needs Attention", attn_cnt)

st.divider()

col1, col2 = st.columns(2)
with col1:
    grade_counts = stu_summary["grade"].value_counts().reindex(["A", "B", "C", "D", "E", "F"], fill_value=0).reset_index()
    grade_counts.columns = ["Grade", "Students"]
    fig_g = px.bar(grade_counts, x="Grade", y="Students", color="Grade", title="Grade Distribution (A–F)")
    st.plotly_chart(fig_g, use_container_width=True)

with col2:
    sub_avg = f_marks.groupby("subject_name", as_index=False)["marks_obtained"].mean().sort_values("marks_obtained")
    fig_s = px.bar(sub_avg, x="marks_obtained", y="subject_name", orientation="h", title="Subject-Wise Average Marks")
    fig_s.add_vline(x=40, line_dash="dash", line_color="red")
    st.plotly_chart(fig_s, use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    fig_sc = px.scatter(
        stu_summary, x="attendance_pct", y="avg_marks", color="status",
        hover_data=["student_id", "student_name", "class"],
        title="Attendance % vs. Average Marks",
        color_discrete_map={"PASS": "#1F4E78", "FAIL": "#DC2626"},
    )
    fig_sc.add_vline(x=75, line_dash="dash", line_color="orange")
    fig_sc.add_hline(y=40, line_dash="dot", line_color="red")
    st.plotly_chart(fig_sc, use_container_width=True)

with col4:
    cls_avg = stu_summary.groupby("class", as_index=False).agg(avg_marks=("avg_marks", "mean"), attendance_pct=("attendance_pct", "mean"))
    fig_c = px.bar(cls_avg, x="class", y=["avg_marks", "attendance_pct"], barmode="group", title="Class-Wise Performance & Attendance")
    st.plotly_chart(fig_c, use_container_width=True)

st.subheader("Student Performance & Attention Table")
st.dataframe(
    stu_summary[["student_id", "student_name", "class", "section", "semester", "avg_marks", "attendance_pct", "grade", "status", "attention_flag"]]
    .sort_values(["attention_flag", "avg_marks"], ascending=[False, True]),
    use_container_width=True,
    hide_index=True,
)
