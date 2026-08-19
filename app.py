import json
import streamlit as st
from abc import ABC, abstractmethod
from pathlib import Path

# ----------------------------------------------------------------------------
# DATA LAYER
# ----------------------------------------------------------------------------

DATABASE = "school_data.json"


def load_data():
    if Path(DATABASE).exists():
        with open(DATABASE, "r") as f:
            content = f.read()
            if content:
                return json.loads(content)
    return {"students": [], "teachers": []}


if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data


def save():
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


# ----------------------------------------------------------------------------
# DOMAIN MODEL  (same shape as the original script, adapted for Streamlit —
# input()/print() calls become method arguments and return values)
# ----------------------------------------------------------------------------

class Persons(ABC):

    @abstractmethod
    def get_roles(self):
        pass

    @abstractmethod
    def register(self, *args, **kwargs):
        pass

    @abstractmethod
    def show_details(self, *args, **kwargs):
        pass

    @staticmethod
    def validate_email(email):
        return "@" in email and "." in email


class Student(Persons):

    def get_roles(self):
        return "Student"

    def register(self, name, age, email, roll_no):
        if not name.strip() or not roll_no.strip():
            return False, "Name and roll number are required."

        if not Persons.validate_email(email):
            return False, "That email address doesn't look valid."

        for i in data["students"]:
            if i["roll_no"] == roll_no:
                return False, f"Roll number {roll_no} is already on file."

        data["students"].append(
            {"name": name.strip(), "age": age, "roll_no": roll_no.strip(), "grades": {}}
        )
        save()
        return True, f"{name} has been registered under roll number {roll_no}."

    def show_details(self, roll_no):
        for s in data["students"]:
            if s["roll_no"] == roll_no:
                grades = s["grades"]
                avg = sum(grades.values()) / len(grades) if grades else 0
                return {
                    "name": s["name"],
                    "roll_no": s["roll_no"],
                    "age": s["age"],
                    "grades": grades,
                    "average": avg,
                }
        return None

    def add_grades(self, roll_no, subject, marks):
        if not subject.strip():
            return False, "Enter a subject name."

        for i in data["students"]:
            if i["roll_no"] == roll_no:
                i["grades"][subject.strip()] = float(marks)
                save()
                return True, f"Recorded {subject} = {marks} for {i['name']}."

        return False, "Student not found."


class Teacher(Persons):

    def get_roles(self):
        return "Teacher"

    def register(self, name, age, email, subject, emp_id):
        if not name.strip() or not emp_id.strip():
            return False, "Name and employee ID are required."

        if not Persons.validate_email(email):
            return False, "That email address doesn't look valid."

        for i in data["teachers"]:
            if i["emp_id"] == emp_id:
                return False, f"Employee ID {emp_id} is already on file."

        data["teachers"].append(
            {"name": name.strip(), "age": age, "emp_id": emp_id.strip(), "subject": subject.strip()}
        )
        save()
        return True, f"{name} has been registered as faculty (ID {emp_id})."

    def show_details(self, emp_id):
        for t in data["teachers"]:
            if t["emp_id"] == emp_id:
                return {
                    "name": t["name"],
                    "subject": t["subject"],
                    "emp_id": t["emp_id"],
                    "age": t["age"],
                }
        return None


stud = Student()
tea = Teacher()

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------

st.set_page_config(
    page_title="The Roll Book — Student & Faculty Register",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# DESIGN SYSTEM
# Palette   — Ink Navy #1C2541 / Parchment #FBF8F2 / Card Ivory #FFFDF8
#             Brass #B08B4F / Forest #2F6F4E / Brick #A63D40 / Slate #5B6472
# Type      — Display: Fraunces  · Body: Inter  · Data/IDs: JetBrains Mono
# Signature — ledger "index card" directory, ruled banner header, brass rules
# ----------------------------------------------------------------------------

st.markdown(
    """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,500&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">

<style>
:root{
    --ink:#1C2541;
    --ink-soft:#2C3A5E;
    --parchment:#FBF8F2;
    --card:#FFFDF8;
    --brass:#B08B4F;
    --brass-light:#DCC28E;
    --forest:#2F6F4E;
    --brick:#A63D40;
    --slate:#5B6472;
    --hairline: rgba(28,37,65,0.12);
}

html{ color-scheme: light; }

html, body, [data-testid="stAppViewContainer"]{
    background-color: var(--parchment) !important;
}

* { font-family: 'Inter', sans-serif; }

h1, h2, h3, h4, .display-font {
    font-family: 'Fraunces', serif !important;
    color: var(--ink) !important;
    letter-spacing: -0.01em;
}

code, .mono {
    font-family: 'JetBrains Mono', monospace !important;
}
[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    color: var(--ink) !important;
    font-weight: 600 !important;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{
    background-color: var(--ink);
    border-right: 1px solid rgba(255,255,255,0.06);
}
[data-testid="stSidebar"] * { color: #EDE7D9 !important; }
.sidebar-brand {
    font-family: 'Fraunces', serif;
    font-size: 1.55rem;
    font-weight: 600;
    color: #F6EFDD !important;
    line-height: 1.15;
    margin-bottom: 0.1rem;
}
.sidebar-tagline {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.14em;
    color: var(--brass-light) !important;
    text-transform: uppercase;
    margin-bottom: 1.4rem;
}
.sidebar-divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.14);
    margin: 0.9rem 0 1.1rem 0;
}
/* ---------- Sidebar navigation (ledger tabs, not plain radio dots) ---------- */
[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] {
    gap: 0 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.72rem 0.85rem !important;
    margin-bottom: 0 !important;
    border-left: 3px solid transparent;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    border-radius: 2px;
    transition: background 0.15s ease, border-color 0.15s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(220,194,142,0.08);
    border-left-color: rgba(220,194,142,0.45);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-size: 0.95rem !important;
    color: #C9CEDA !important;
    margin: 0 !important;
    font-weight: 500 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label [role="radio"] {
    border-color: var(--brass-light) !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has([aria-checked="true"]) {
    background: rgba(220,194,142,0.16);
    border-left-color: var(--brass);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has([aria-checked="true"]) p {
    color: #F8F3E6 !important;
    font-weight: 700 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label [role="radio"][aria-checked="true"] {
    background-color: var(--brass) !important;
    border-color: var(--brass) !important;
}

/* ---------- Ledger banner (page header) ---------- */
.ledger-banner {
    background: linear-gradient(135deg, var(--ink) 0%, var(--ink-soft) 100%);
    border-radius: 4px;
    padding: 2.1rem 2.3rem 1.7rem 2.3rem;
    margin-bottom: 1.6rem;
    position: relative;
    overflow: hidden;
    border: 1px solid rgba(176,139,79,0.35);
}
.ledger-banner::after{
    content:"";
    position:absolute; left:0; right:0; bottom:0;
    height: 4px;
    background: linear-gradient(90deg, var(--brass), transparent 85%);
}
.ledger-eyebrow{
    font-family:'JetBrains Mono', monospace;
    font-size:0.72rem;
    letter-spacing:0.18em;
    text-transform:uppercase;
    color: var(--brass-light);
    margin-bottom: 0.55rem;
}
.ledger-title{
    font-family:'Fraunces', serif;
    font-weight:600;
    font-size: 2.15rem;
    color:#F8F3E6;
    margin: 0;
    line-height:1.1;
}
.ledger-sub{
    font-family:'Inter', sans-serif;
    font-size:0.95rem;
    color:#C9CEDA;
    margin-top:0.5rem;
}

/* ---------- Section labels ---------- */
.section-label{
    font-family:'JetBrains Mono', monospace;
    font-size:0.72rem;
    letter-spacing:0.16em;
    text-transform:uppercase;
    color:var(--brass);
    border-bottom: 1px solid var(--hairline);
    padding-bottom:0.5rem;
    margin: 1.6rem 0 1rem 0;
}

/* ---------- Index / catalog card (directory) ---------- */
.index-card{
    background: var(--card);
    border: 1px dashed var(--hairline);
    border-radius: 2px;
    padding: 1.1rem 1.2rem 1.2rem 1.2rem;
    margin-bottom: 1rem;
    position: relative;
}
.index-card::before{
    content:"";
    position:absolute; top:-1px; left:14px; right:14px; height:2px;
    background: var(--brass);
}
.index-name{
    font-family:'Fraunces', serif;
    font-weight:600;
    font-size:1.15rem;
    color: var(--ink);
    margin-bottom:0.15rem;
}
.index-id{
    font-family:'JetBrains Mono', monospace;
    font-size:0.78rem;
    color: var(--brass);
    letter-spacing:0.04em;
    margin-bottom:0.6rem;
}
.index-row{
    font-size:0.86rem;
    color: var(--slate);
    margin-bottom:0.15rem;
}
.grade-chip{
    display:inline-block;
    font-family:'JetBrains Mono', monospace;
    font-size:0.72rem;
    padding: 0.12rem 0.5rem;
    border-radius: 20px;
    margin: 0.15rem 0.3rem 0 0;
    border: 1px solid var(--hairline);
    color: var(--ink);
}

/* ---------- Metrics ---------- */
[data-testid="stMetric"]{
    background: var(--card);
    border: 1px solid var(--hairline);
    border-left: 3px solid var(--brass);
    border-radius: 3px;
    padding: 0.9rem 1rem 0.6rem 1rem;
}
[data-testid="stMetricLabel"]{
    font-family:'JetBrains Mono', monospace !important;
    letter-spacing:0.08em;
    text-transform: uppercase;
    font-size: 0.7rem !important;
    color: var(--slate) !important;
}

/* ---------- Buttons ---------- */
.stButton>button, .stFormSubmitButton>button{
    background-color: var(--ink) !important;
    color: #F6EFDD !important;
    border: 1px solid var(--ink) !important;
    border-radius: 2px !important;
    font-family:'Inter', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: 0.02em;
    padding: 0.5rem 1.3rem !important;
    transition: all 0.15s ease;
}
.stButton>button:hover, .stFormSubmitButton>button:hover{
    background-color: var(--brass) !important;
    border-color: var(--brass) !important;
    color: var(--ink) !important;
}

/* ---------- Inputs ---------- */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
.stTextInput label, .stNumberInput label, .stSelectbox label, .stTextArea label {
    color: var(--ink) !important;
    font-weight: 500 !important;
}
.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
.stSelectbox [data-baseweb="select"] > div {
    background-color: var(--card) !important;
    color: var(--ink) !important;
    border: 1px solid var(--hairline) !important;
    border-radius: 2px !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder {
    color: var(--slate) !important;
    opacity: 0.7;
}
.stNumberInput button {
    background-color: var(--card) !important;
    color: var(--ink) !important;
    border-color: var(--hairline) !important;
}
.stSelectbox [data-baseweb="select"] span { color: var(--ink) !important; }
div[data-baseweb="popover"] li { color: var(--ink) !important; }

/* ---------- Divider ---------- */
hr { border-top: 1px solid var(--hairline); }

/* ---------- Empty state ---------- */
.empty-state{
    border: 1px dashed var(--hairline);
    border-radius: 3px;
    padding: 2rem;
    text-align:center;
    color: var(--slate);
    font-family:'Inter', sans-serif;
}
.empty-state .headline{
    font-family:'Fraunces', serif;
    color: var(--ink);
    font-size: 1.2rem;
    margin-bottom:0.35rem;
}
</style>
""",
    unsafe_allow_html=True,
)


def banner(eyebrow: str, title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="ledger-banner">
            <div class="ledger-eyebrow">{eyebrow}</div>
            <div class="ledger-title">{title}</div>
            <div class="ledger-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_label(text: str):
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def empty_state(headline: str, body: str):
    st.markdown(
        f"""
        <div class="empty-state">
            <div class="headline">{headline}</div>
            <div>{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def grade_color(score: float) -> str:
    if score >= 85:
        return "#2F6F4E"   # forest
    if score >= 70:
        return "#B08B4F"   # brass
    if score >= 50:
        return "#C97B2E"   # amber
    return "#A63D40"       # brick


# ----------------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------------------------------------------------

with st.sidebar:
    st.markdown('<div class="sidebar-brand">The Roll Book</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-tagline">Academic Records Office</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        [
            "Overview",
            "Register a Student",
            "Register a Teacher",
            "Record Grades",
            "Student Directory",
            "Teacher Directory",
        ],
        label_visibility="collapsed",
    )

    st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
    st.markdown(
        f'<div class="sidebar-tagline">{len(data["students"])} students &nbsp;·&nbsp; '
        f'{len(data["teachers"])} faculty</div>',
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# OVERVIEW
# ----------------------------------------------------------------------------

if page == "Overview":
    banner(
        "Academic Records Office",
        "Overview",
        "A single ledger for every student and teacher on file.",
    )

    all_scores = [m for s in data["students"] for m in s["grades"].values()]
    avg_score = sum(all_scores) / len(all_scores) if all_scores else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Students Enrolled", len(data["students"]))
    c2.metric("Faculty on Record", len(data["teachers"]))
    c3.metric("School-Wide Average", f"{avg_score:.1f}" if all_scores else "—")

    section_label("Class Average by Subject")

    subject_totals = {}
    for s in data["students"]:
        for subject, mark in s["grades"].items():
            subject_totals.setdefault(subject, []).append(mark)

    if subject_totals:
        subject_averages = {subj: sum(v) / len(v) for subj, v in subject_totals.items()}
        cols = st.columns(min(len(subject_averages), 4) or 1)
        for i, (subj, avg) in enumerate(subject_averages.items()):
            with cols[i % len(cols)]:
                st.markdown(
                    f"""<div class="index-card">
                        <div class="index-id">{subj.upper()}</div>
                        <div class="index-name" style="color:{grade_color(avg)};">{avg:.1f}</div>
                        <div class="index-row">average score</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
    else:
        empty_state(
            "No grades recorded yet",
            "Once grades are added under Record Grades, subject averages will appear here.",
        )

    section_label("Recently Registered")
    recent_students = data["students"][-3:][::-1]
    recent_teachers = data["teachers"][-3:][::-1]

    if recent_students or recent_teachers:
        cols = st.columns(3)
        idx = 0
        for s in recent_students:
            with cols[idx % 3]:
                st.markdown(
                    f"""<div class="index-card">
                        <div class="index-name">{s['name']}</div>
                        <div class="index-id">STUDENT · ROLL {s['roll_no']}</div>
                        <div class="index-row">Age {s['age']} · {len(s['grades'])} subject(s) on file</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
            idx += 1
        for t in recent_teachers:
            with cols[idx % 3]:
                st.markdown(
                    f"""<div class="index-card">
                        <div class="index-name">{t['name']}</div>
                        <div class="index-id">FACULTY · ID {t['emp_id']}</div>
                        <div class="index-row">Teaches {t['subject']} · Age {t['age']}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
            idx += 1
    else:
        empty_state("The ledger is empty", "Register a student or teacher to begin.")

# ----------------------------------------------------------------------------
# REGISTER STUDENT
# ----------------------------------------------------------------------------

elif page == "Register a Student":
    banner("New Entry", "Register a Student", "Add a student to the permanent record.")

    with st.form("register_student_form", clear_on_submit=True):
        section_label("Student Particulars")
        col1, col2 = st.columns(2)
        name = col1.text_input("Full name")
        age = col2.number_input("Age", min_value=3, max_value=100, step=1, value=15)
        col3, col4 = st.columns(2)
        email = col3.text_input("Email address")
        roll_no = col4.text_input("Roll number")

        submitted = st.form_submit_button("Add to Register")

        if submitted:
            ok, message = stud.register(name, int(age), email, roll_no)
            if ok:
                st.success(message)
            else:
                st.error(message)

# ----------------------------------------------------------------------------
# REGISTER TEACHER
# ----------------------------------------------------------------------------

elif page == "Register a Teacher":
    banner("New Entry", "Register a Teacher", "Add a teacher to the faculty record.")

    with st.form("register_teacher_form", clear_on_submit=True):
        section_label("Faculty Particulars")
        col1, col2 = st.columns(2)
        name = col1.text_input("Full name")
        age = col2.number_input("Age", min_value=18, max_value=100, step=1, value=30)
        col3, col4 = st.columns(2)
        email = col3.text_input("Email address")
        subject = col4.text_input("Subject taught")
        emp_id = st.text_input("Employee ID")

        submitted = st.form_submit_button("Add to Register")

        if submitted:
            ok, message = tea.register(name, int(age), email, subject, emp_id)
            if ok:
                st.success(message)
            else:
                st.error(message)

# ----------------------------------------------------------------------------
# RECORD GRADES
# ----------------------------------------------------------------------------

elif page == "Record Grades":
    banner("Assessment Entry", "Record Grades", "Log a subject mark against a student's file.")

    if not data["students"]:
        empty_state("No students on file", "Register a student first before recording grades.")
    else:
        options = {f"{s['name']} — Roll {s['roll_no']}": s["roll_no"] for s in data["students"]}
        with st.form("add_grade_form", clear_on_submit=True):
            section_label("Grade Entry")
            choice = st.selectbox("Student", list(options.keys()))
            col1, col2 = st.columns(2)
            subject = col1.text_input("Subject")
            marks = col2.number_input("Marks", min_value=0.0, max_value=100.0, step=0.5, value=75.0)

            submitted = st.form_submit_button("Save Grade")

            if submitted:
                roll_no = options[choice]
                ok, message = stud.add_grades(roll_no, subject, marks)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

# ----------------------------------------------------------------------------
# STUDENT DIRECTORY
# ----------------------------------------------------------------------------

elif page == "Student Directory":
    banner("Full Record", "Student Directory", f"{len(data['students'])} student file(s) on record.")

    search = st.text_input("Search by name or roll number", placeholder="e.g. Ahmed or 014")

    students = data["students"]
    if search:
        q = search.lower()
        students = [s for s in students if q in s["name"].lower() or q in s["roll_no"].lower()]

    if not students:
        empty_state("No matching students", "Try a different name or roll number, or register a new student.")
    else:
        cols = st.columns(3)
        for i, s in enumerate(students):
            details = stud.show_details(s["roll_no"])
            grades = details["grades"]
            avg = details["average"] if grades else None
            chips = "".join(
                f'<span class="grade-chip">{subj}: {mark:g}</span>' for subj, mark in grades.items()
            )
            avg_color = grade_color(avg) if avg is not None else "var(--slate)"
            with cols[i % 3]:
                st.markdown(
                    f"""<div class="index-card">
                        <div class="index-name">{details['name']}</div>
                        <div class="index-id">ROLL NO. {details['roll_no']} · AGE {details['age']}</div>
                        <div class="index-row">{chips if chips else 'No grades recorded'}</div>
                        <div class="index-row" style="margin-top:0.5rem; color:{avg_color}; font-weight:600;">
                            Average: {f"{avg:.1f}" if avg is not None else "—"}
                        </div>
                    </div>""",
                    unsafe_allow_html=True,
                )

# ----------------------------------------------------------------------------
# TEACHER DIRECTORY
# ----------------------------------------------------------------------------

elif page == "Teacher Directory":
    banner("Full Record", "Teacher Directory", f"{len(data['teachers'])} faculty file(s) on record.")

    search = st.text_input("Search by name or employee ID", placeholder="e.g. Khan or T-002")

    teachers = data["teachers"]
    if search:
        q = search.lower()
        teachers = [t for t in teachers if q in t["name"].lower() or q in t["emp_id"].lower()]

    if not teachers:
        empty_state("No matching teachers", "Try a different name or employee ID, or register a new teacher.")
    else:
        cols = st.columns(3)
        for i, t in enumerate(teachers):
            details = tea.show_details(t["emp_id"])
            with cols[i % 3]:
                st.markdown(
                    f"""<div class="index-card">
                        <div class="index-name">{details['name']}</div>
                        <div class="index-id">EMP ID {details['emp_id']} · AGE {details['age']}</div>
                        <div class="index-row">Subject: {details['subject'] or '—'}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )