import streamlit as st
import json
import os
import re

st.set_page_config(
    page_title="Training Center",
    page_icon="🎓",
    layout="wide"
)

USERS_FILE = "users.json"
PRICES_FILE = "prices.json"

if os.path.exists(USERS_FILE):
    with open(USERS_FILE, "r") as file:
        users = json.load(file)
else:
    users = {}

if os.path.exists(PRICES_FILE):
    with open(PRICES_FILE, "r") as file:
        prices = json.load(file)
else:
    prices = {
        "Python":70000,
        "Java":90000,
        "Scratch":60000,
        "Web Development":69999
    }

    with open(PRICES_FILE,"w") as file:
        json.dump(prices,file,indent=4)


def save_users():
    with open(USERS_FILE,"w") as file:
        json.dump(users,file,indent=4)


def save_prices():
    with open(PRICES_FILE,"w") as file:
        json.dump(prices,file,indent=4)

def check_password(password):
    pattern = r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$"
    return re.match(pattern, password)



if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = ""


def signup():

    st.subheader("📝 Create Account")

    username = st.text_input("Username", key="su_user")
    password = st.text_input("Password", type="password", key="su_pass")

    role = st.selectbox(
        "Account Type",
        ["manager", "admin", "staff"]
    )

    if st.button("Create Account"):

        if username in users:
            st.error("Username already exists.")

        elif not check_password(password):
            st.error("""
Password must contain:
- At least 8 characters
- One uppercase letter
- One lowercase letter
- One number
- One special character (@$!%*?&)
""")

        else:

            users[username] = {
                "password": password,
                "role": role
            }

            save_users()

            st.success("Account created successfully!")

def login():

    st.subheader("🔐 Login")

    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")

    if st.button("Login"):

        if username in users:

            if users[username]["password"] == password:

                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.role = users[username]["role"]

                st.rerun()

        st.error("Invalid Username or Password")


def view_prices():

    st.subheader("📚 Course Prices")

    table = []

    for course, price in prices.items():
        table.append({
            "Course":course,
            "Price":f"₦{price:,}"
        })

    st.table(table)


def change_prices():

    st.subheader("💰 Change Course Prices")

    course = st.selectbox(
        "Select Course",
        list(prices.keys())
    )

    new_price = st.number_input(
        "New Price",
        min_value=0,
        value=prices[course]
    )

    if st.button("Update Price"):

        prices[course] = int(new_price)

        save_prices()

        st.success("Price Updated Successfully!")

def generate_income():

    st.subheader("📊 Monthly Income Generator")

    col1, col2 = st.columns(2)

    with col1:
        python_students = st.number_input(
            "Python Students",
            min_value=0,
            value=0
        )

        java_students = st.number_input(
            "Java Students",
            min_value=0,
            value=0
        )

    with col2:
        scratch_students = st.number_input(
            "Scratch Students",
            min_value=0,
            value=0
        )

        web_students = st.number_input(
            "Web Development Students",
            min_value=0,
            value=0
        )

    if st.button("Generate Report"):

        python_income = python_students * prices["Python"]
        java_income = java_students * prices["Java"]
        scratch_income = scratch_students * prices["Scratch"]
        web_income = web_students * prices["Web Development"]

        total_income = (
            python_income
            + java_income
            + scratch_income
            + web_income
        )

        st.success("Income Report Generated!")

        st.subheader("Income Report")

        st.metric("Total Income", f"₦{total_income:,}")

        report = [
            {
                "Course":"Python",
                "Students":python_students,
                "Income":f"₦{python_income:,}"
            },
            {
                "Course":"Java",
                "Students":java_students,
                "Income":f"₦{java_income:,}"
            },
            {
                "Course":"Scratch",
                "Students":scratch_students,
                "Income":f"₦{scratch_income:,}"
            },
            {
                "Course":"Web Development",
                "Students":web_students,
                "Income":f"₦{web_income:,}"
            }
        ]

        st.table(report)

        text_report = f"""
        ===== MONTHLY INCOME REPORT =====

Python Students: {python_students}
Python Income: ₦{python_income:,}

Java Students: {java_students}
Java Income: ₦{java_income:,}

Scratch Students: {scratch_students}
Scratch Income: ₦{scratch_income:,}

Web Development Students: {web_students}
Web Development Income: ₦{web_income:,}

==============================

TOTAL INCOME: ₦{total_income:,}
"""

        with open("income.txt","w",encoding="utf-8") as file:
            file.write(text_report)

        st.download_button(
            "📥 Download Income Report",
            data=text_report,
            file_name="income_report.txt",
            mime="text/plain"
        )


st.sidebar.title("🎓 Training Center")

if not st.session_state.logged_in:

    page = st.sidebar.radio(
        "Navigation",
        ["Login","Sign Up"]
    )

    if page == "Login":
        login()

    else:
        signup()

else:

    st.sidebar.success(
        f"Welcome {st.session_state.username}"
    )

    role = st.session_state.role

    if role == "manager":

        choice = st.sidebar.radio(
            "Menu",
            [
                "View Prices",
                "Change Prices",
                "Generate Income"
            ]
        )

    elif role == "admin":

        choice = st.sidebar.radio(
            "Menu",
            [
                "View Prices",
                "Generate Income"
            ]
        )

    else:

        choice = "Generate Income"

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""

        st.rerun()


    st.title("🎓 Training Center Dashboard")

    st.write(f"Logged in as **{role.title()}**")

    if choice == "View Prices":
        view_prices()

    elif choice == "Change Prices":
        change_prices()

    elif choice == "Generate Income":
        generate_income()


