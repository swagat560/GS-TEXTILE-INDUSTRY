import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

st.set_page_config(
    page_title="Shri SS Painting Contractor",
    page_icon="🎨",
    layout="wide"
)

db = sqlite3.connect("shri_ss.db", check_same_thread=False)

db.execute("""
CREATE TABLE IF NOT EXISTS projects(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT,
 client TEXT,
 amount REAL,
 status TEXT
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS expenses(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 category TEXT,
 amount REAL
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS workers(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT,
 phone TEXT,
 salary REAL
)
""")

db.commit()

st.markdown("""
<style>
.stApp {background:#f1f5f9;}
[data-testid="stSidebar"] {
 background:#14243e;
}
[data-testid="stSidebar"] * {
 color:white;
}
div[data-testid="stMetric"] {
 background:white;
 padding:20px;
 border-radius:12px;
 box-shadow:0 3px 12px #0001;
}
h1 {color:#14243e;}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🎨 SHRI SS")
st.sidebar.caption("PAINTING CONTRACTOR")
menu = st.sidebar.radio(
    "MAIN MENU",
    ["Dashboard","Projects","Expenses","Workers","Reports"]
)

def get_data(table):
    return pd.read_sql_query(
        f"SELECT * FROM {table}", db
    )

projects = get_data("projects")
expenses = get_data("expenses")
workers = get_data("workers")

income = projects["amount"].sum()
cost = expenses["amount"].sum()
profit = income-cost

if menu == "Dashboard":

    st.title("श्री SS Painting Contractor")
    st.caption("Business Management Dashboard")

    a,b,c,d = st.columns(4)
    a.metric("Total Projects",len(projects))
    b.metric("Total Income",f"₹{income:,.0f}")
    c.metric("Total Expenses",f"₹{cost:,.0f}")
    d.metric("Net Profit",f"₹{profit:,.0f}")

    st.divider()

    left,right = st.columns(2)

    with left:
        st.subheader("Project Status")
        if not projects.empty:
            fig=px.pie(
                projects,names="status",
                hole=.5
            )
            st.plotly_chart(
                fig,use_container_width=True
            )
        else:
            st.info("No projects added yet.")

    with right:
        st.subheader("Business Finance")
        chart=pd.DataFrame({
            "Type":["Income","Expenses","Profit"],
            "Amount":[income,cost,profit]
        })
        fig=px.bar(
            chart,x="Type",y="Amount",
            color="Type"
        )
        st.plotly_chart(
            fig,use_container_width=True
        )

    st.subheader("Recent Projects")
    st.dataframe(projects,use_container_width=True)

elif menu == "Projects":

    st.title("🏗️ Project Management")

    with st.form("project"):
        name=st.text_input("Project Name")
        client=st.text_input("Client Name")
        amount=st.number_input(
            "Contract Amount ₹",min_value=0.0
        )
        status=st.selectbox(
            "Status",["Pending","Running","Completed"]
        )
        submit=st.form_submit_button("Add Project")

        if submit:
            if name.strip():
                db.execute(
                    """INSERT INTO projects
                    (name,client,amount,status)
                    VALUES(?,?,?,?)""",
                    (name,client,amount,status)
                )
                db.commit()
                st.success("Project Added!")
                st.rerun()
            else:
                st.error("Enter project name.")

    st.dataframe(
        get_data("projects"),
        use_container_width=True
    )

elif menu == "Expenses":

    st.title("💰 Expense Management")

    with st.form("expense"):
        category=st.selectbox(
            "Expense Type",
            ["Paint","Labour","Material","Transport","Other"]
        )
        amount=st.number_input(
            "Amount ₹",min_value=0.0
        )
        submit=st.form_submit_button("Save Expense")

        if submit:
            db.execute(
                "INSERT INTO expenses(category,amount) VALUES(?,?)",
                (category,amount)
            )
            db.commit()
            st.success("Expense Saved!")
            st.rerun()

    st.dataframe(
        get_data("expenses"),
        use_container_width=True
    )

elif menu == "Workers":

    st.title("👷 Worker Management")

    with st.form("worker"):
        name=st.text_input("Worker Name")
        phone=st.text_input("Mobile Number")
        salary=st.number_input(
            "Daily Wage ₹",min_value=0.0
        )
        submit=st.form_submit_button("Add Worker")

        if submit:
            if name.strip():
                db.execute(
                    """INSERT INTO workers
                    (name,phone,salary)
                    VALUES(?,?,?)""",
                    (name,phone,salary)
                )
                db.commit()
                st.success("Worker Added!")
                st.rerun()
            else:
                st.error("Enter worker name.")

    st.dataframe(
        get_data("workers"),
        use_container_width=True
    )

elif menu == "Reports":

    st.title("📊 Business Reports")

    st.metric("Total Income",f"₹{income:,.2f}")
    st.metric("Total Expenses",f"₹{cost:,.2f}")
    st.metric("Net Profit",f"₹{profit:,.2f}")

    if not projects.empty:
        st.download_button(
            "Download Project Report",
            projects.to_csv(index=False),
            "projects.csv"
        )

    if not expenses.empty:
        st.download_button(
            "Download Expense Report",
            expenses.to_csv(index=False),
            "expenses.csv"
        )

st.sidebar.divider()
st.sidebar.caption("© Shri SS Painting Contractor")