import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import plotly.express as px

st.set_page_config(
    page_title="GrievanceIQ",
    page_icon="📊",
    layout="wide"
)

DB = "grievances.db"

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            category TEXT,
            location TEXT,
            date TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)
    conn.commit()
    conn.close()

def save_complaint(title, description, category, location):
    conn = sqlite3.connect(DB)
    conn.execute("""
        INSERT INTO complaints
        (title, description, category, location, date, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        title,
        description,
        category,
        location,
        datetime.now().strftime("%Y-%m-%d"),
        "Pending"
    ))
    conn.commit()
    conn.close()

def get_complaints():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query(
        "SELECT * FROM complaints ORDER BY id DESC",
        conn
    )
    conn.close()
    return df

init_db()

# ---------------- SIDEBAR ----------------

st.sidebar.title("GrievanceIQ")
st.sidebar.caption("Root Cause Intelligence System")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Submit Complaint", "Complaint Records"]
)

# ---------------- ROOT CAUSE ANALYSIS ----------------

def find_root_cause(category):
    causes = {
        "Internet/Wi-Fi":
            "Possible network infrastructure or connectivity issue",

        "Electricity":
            "Possible electrical maintenance or power supply issue",

        "Water":
            "Possible pipeline, pump or water supply issue",

        "Cleanliness":
            "Possible cleaning schedule or maintenance issue",

        "Classroom":
            "Possible classroom maintenance issue",

        "Other":
            "Further investigation is required"
    }

    return causes.get(category, "Further investigation is required")

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("📊 Grievance Intelligence Dashboard")
    st.write("Monitor complaints and identify recurring problems.")

    df = get_complaints()

    total = len(df)

    pending = 0
    resolved = 0

    if total > 0:
        pending = len(df[df["status"] == "Pending"])
        resolved = len(df[df["status"] == "Resolved"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Complaints", total)
    col2.metric("Pending", pending)
    col3.metric("Resolved", resolved)

    if total > 0:
        repeated = int(
            (df.groupby(["category", "location"])
             .size() >= 3).sum()
        )
    else:
        repeated = 0

    col4.metric("Recurring Issues", repeated)

    st.divider()

    if total == 0:
        st.info("No complaints yet. Submit your first complaint!")
    else:

        st.subheader("Complaints by Category")

        category_counts = df["category"].value_counts()

        fig = px.bar(
            x=category_counts.index,
            y=category_counts.values,
            labels={
                "x": "Category",
                "y": "Number of Complaints"
            },
            title="Complaint Analysis"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("🚨 Recurring Problems")

        recurring = (
            df.groupby(["category", "location"])
            .size()
            .reset_index(name="complaint_count")
        )

        recurring = recurring[
            recurring["complaint_count"] >= 3
        ]

        if len(recurring) == 0:
            st.success("No recurring issues detected yet.")
        else:

            for _, row in recurring.iterrows():

                st.warning(
                    f"Repeated issue: {row['category']} | "
                    f"Location: {row['location']} | "
                    f"Complaints: {row['complaint_count']}"
                )

                st.write(
                    "**Possible Root Cause:**",
                    find_root_cause(row["category"])
                )

                st.write(
                    "**Recommended Action:** "
                    "Inspect the location and take preventive action."
                )

        st.subheader("Recent Complaints")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

# ---------------- SUBMIT COMPLAINT ----------------

elif page == "Submit Complaint":

    st.title("📝 Submit a Complaint")

    with st.form("complaint_form"):

        title = st.text_input("Complaint Title")

        description = st.text_area(
            "Describe your problem"
        )

        category = st.selectbox(
            "Category",
            [
                "Internet/Wi-Fi",
                "Electricity",
                "Water",
                "Cleanliness",
                "Classroom",
                "Other"
            ]
        )

        location = st.selectbox(
            "Location",
            [
                "Block A",
                "Block B",
                "Library",
                "Computer Lab",
                "Hostel",
                "Canteen",
                "Other"
            ]
        )

        submitted = st.form_submit_button(
            "Submit Complaint"
        )

        if submitted:

            if title.strip() and description.strip():

                save_complaint(
                    title,
                    description,
                    category,
                    location
                )

                st.success("Complaint submitted successfully!")
                st.info("Your complaint has been registered.")

            else:
                st.error("Please fill in all required fields.")

# ---------------- COMPLAINT RECORDS ----------------

elif page == "Complaint Records":

    st.title("📋 Complaint Records")

    df = get_complaints()

    if df.empty:

        st.info("No complaints available.")

    else:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        complaint_id = st.number_input(
            "Enter complaint ID to resolve",
            min_value=1,
            step=1
        )

        if st.button("Mark as Resolved"):

            conn = sqlite3.connect(DB)

            conn.execute(
                "UPDATE complaints SET status='Resolved' WHERE id=?",
                (complaint_id,)
            )

            conn.commit()
            conn.close()

            st.success("Complaint status updated!")

            st.rerun()
            