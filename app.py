import streamlit as st
import json
import pandas as pd
from pathlib import Path
import re

# --------------------------
# Configuration
# --------------------------

DATABASE = "school_data.json"

st.set_page_config(
    page_title="School Management System",
    page_icon="🎓",
    layout="wide"
)

# --------------------------
# Data Functions
# --------------------------

def load_data():
    data = {"students": [], "teachers": []}

    if Path(DATABASE).exists():
        try:
            with open(DATABASE, "r") as f:
                content = f.read()

                if content.strip():
                    data = json.loads(content)

        except (json.JSONDecodeError, OSError):
            st.error("Database file corrupted or unreadable.")

    return data


def save_data(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))


# --------------------------
# Load Database
# --------------------------

data = load_data()

# --------------------------
# Title
# --------------------------

st.title("🎓 School Management System")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Register Student",
        "Register Teacher",
        "Add Grades",
        "View Students",
        "View Teachers",
        "Analytics"
    ]
)

# --------------------------
# Dashboard
# --------------------------

if menu == "Dashboard":

    st.header("📊 Dashboard")

    total_grades = sum(
        len(student["grades"])
        for student in data["students"]
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Students", len(data["students"]))

    with col2:
        st.metric("Teachers", len(data["teachers"]))

    with col3:
        st.metric("Grades Recorded", total_grades)

# --------------------------
# Register Student
# --------------------------

elif menu == "Register Student":

    st.header("👨‍🎓 Register Student")

    with st.form("student_form"):

        name = st.text_input("Student Name")
        age = st.number_input(
            "Age",
            min_value=1,
            max_value=100,
            value=18
        )
        email = st.text_input("Email")
        roll_no = st.text_input("Roll Number")

        submit = st.form_submit_button(
            "Register Student"
        )

        if submit:

            if not name.strip():
                st.error("Name cannot be empty")

            elif not roll_no.strip():
                st.error("Roll Number cannot be empty")

            elif not validate_email(email):
                st.error("Invalid Email")

            else:

                exists = any(
                    s["roll_no"] == roll_no
                    for s in data["students"]
                )

                if exists:
                    st.error("Student already exists")

                else:

                    data["students"].append(
                        {
                            "name": name.strip(),
                            "age": int(age),
                            "email": email.strip(),
                            "roll_no": roll_no.strip(),
                            "grades": {}
                        }
                    )

                    save_data(data)

                    st.success(
                        "Student Registered Successfully"
                    )
                    st.rerun()

# --------------------------
# Register Teacher
# --------------------------

elif menu == "Register Teacher":

    st.header("👨‍🏫 Register Teacher")

    with st.form("teacher_form"):

        name = st.text_input("Teacher Name")
        age = st.number_input(
            "Age",
            min_value=18,
            max_value=100,
            value=25
        )
        email = st.text_input("Email")
        subject = st.text_input("Subject")
        emp_id = st.text_input("Employee ID")

        submit = st.form_submit_button(
            "Register Teacher"
        )

        if submit:

            if not name.strip():
                st.error("Name cannot be empty")

            elif not subject.strip():
                st.error("Subject cannot be empty")

            elif not emp_id.strip():
                st.error("Employee ID cannot be empty")

            elif not validate_email(email):
                st.error("Invalid Email")

            else:

                exists = any(
                    t["emp_id"] == emp_id
                    for t in data["teachers"]
                )

                if exists:
                    st.error("Teacher already exists")

                else:

                    data["teachers"].append(
                        {
                            "name": name.strip(),
                            "age": int(age),
                            "email": email.strip(),
                            "subject": subject.strip(),
                            "emp_id": emp_id.strip()
                        }
                    )

                    save_data(data)

                    st.success(
                        "Teacher Registered Successfully"
                    )
                    st.rerun()

# --------------------------
# Add Grades
# --------------------------

elif menu == "Add Grades":

    st.header("📝 Add Grades")

    roll_no = st.text_input(
        "Student Roll Number"
    )

    subject = st.text_input(
        "Subject"
    )

    marks = st.number_input(
        "Marks",
        min_value=0.0,
        max_value=100.0,
        value=0.0
    )

    if st.button("Add Grade"):

        if not roll_no.strip():
            st.error("Enter Roll Number")

        elif not subject.strip():
            st.error("Enter Subject")

        else:

            found = False

            for student in data["students"]:

                if student["roll_no"] == roll_no:

                    student["grades"][subject] = float(marks)

                    save_data(data)

                    st.success(
                        "Grade Added Successfully"
                    )

                    found = True
                    st.rerun()

            if not found:
                st.error("Student Not Found")

# --------------------------
# View Students
# --------------------------

elif menu == "View Students":

    st.header("📋 Students")

    if data["students"]:

        rows = []

        for s in data["students"]:

            avg = (
                sum(s["grades"].values())
                / len(s["grades"])
                if s["grades"]
                else 0
            )

            rows.append(
                {
                    "Name": s["name"],
                    "Roll No": s["roll_no"],
                    "Age": s["age"],
                    "Email": s["email"],
                    "Average": round(avg, 2)
                }
            )

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True
        )

    else:
        st.info("No students found")

# --------------------------
# View Teachers
# --------------------------

elif menu == "View Teachers":

    st.header("📋 Teachers")

    if data["teachers"]:

        st.dataframe(
            pd.DataFrame(data["teachers"]),
            use_container_width=True
        )

    else:
        st.info("No teachers found")

# --------------------------
# Analytics
# --------------------------

elif menu == "Analytics":

    st.header("📈 Analytics")

    topper = None
    highest_avg = 0

    for s in data["students"]:

        if s["grades"]:

            avg = (
                sum(s["grades"].values())
                / len(s["grades"])
            )

            if avg > highest_avg:
                highest_avg = avg
                topper = s

    if topper:

        st.success(
            f"🏆 Topper: {topper['name']} | Average: {highest_avg:.2f}"
        )

    else:
        st.info("No grades available")
