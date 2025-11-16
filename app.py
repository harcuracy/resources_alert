# app.py
import streamlit as st
import pandas as pd
import sqlite3
from utils.loader import load_students
from channels.email_sender import send_email
from channels.sms_sender import send_sms
from channels.whatsapp_sender import send_whatsapp
from prompt import email_chain, whatsapp_chain, sms_chain, ranking_chain
from langchain_core.output_parsers import StrOutputParser
from llm.model import get_groq_llm

# ---------------------------
# Initialize LLM
# ---------------------------
llm = get_groq_llm()
parser = StrOutputParser()

# ---------------------------
# Connect to SQLite
# ---------------------------
conn = sqlite3.connect("ekiti_resources.db", check_same_thread=False)
cursor = conn.cursor()

# Ensure sent_resources table exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS sent_resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    resource_title TEXT,
    resource_link TEXT,
    UNIQUE(student_name, resource_link)
)
""")
conn.commit()

# ---------------------------
# Streamlit UI
# ---------------------------
st.title("Resource Recommendation Dashboard")
st.write("Upload a CSV of students to send Email, WhatsApp, and SMS alerts.")

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file)
        st.success(f"CSV loaded successfully: {df.shape[0]} students")
    except Exception as e:
        st.error(f"Error reading CSV: {e}")
        st.stop()

    # Save temporarily
    df.to_csv("uploaded_students.csv", index=False)

    students = load_students("uploaded_students.csv")

    st.write("Generating messages and sending alerts...")

    status_list = []

    for student in students:
        name = student["name"]
        interests = student["interests"]

        # Fetch unsent resources
        resources = []
        for interest in interests:
            cursor.execute("""
                SELECT title, link FROM serp_results
                WHERE category=?
                  AND link NOT IN (
                      SELECT resource_link FROM sent_resources WHERE student_name=?
                  )
                LIMIT 10
            """, (interest, name))
            resources += cursor.fetchall()

        if not resources:
            status_list.append({
                "name": name,
                "email": "No new resources",
                "sms": "No new resources",
                "whatsapp": "No new resources"
            })
            continue

        resources_text = "\n".join([f"{r[0]} ({r[1]})" for r in resources])
        interests_text = ", ".join(interests)

        top_resources = ranking_chain.invoke({
            "name": name,
            "interests": interests_text,
            "resources_text": resources_text
        })

        # Generate messages
        message_email = email_chain.invoke({"name": name, "resources_text": top_resources})
        message_whatsapp = whatsapp_chain.invoke({"name": name, "resources_text": top_resources})
        message_sms = sms_chain.invoke({"name": name, "resources_text": top_resources})

        # Send messages
        try:
            send_email(student, message_email)
            email_status = "Sent"
        except Exception as e:
            email_status = f"Error: {e}"

        try:
            send_sms(student, message_sms)
            sms_status = "Sent"
        except Exception as e:
            sms_status = f"Error: {e}"

        try:
            send_whatsapp(student['name'], student['phone'], message_whatsapp)
            whatsapp_status = "Sent"
        except Exception as e:
            whatsapp_status = f"Error: {e}"

        # Log sent resources
        for line in top_resources.split("\n"):
            if "(" in line and ")" in line:
                title = line.split("(")[0].strip()
                link = line.split("(")[1].replace(")", "").strip()
                try:
                    cursor.execute("""
                        INSERT INTO sent_resources (student_name, resource_title, resource_link)
                        VALUES (?, ?, ?)
                    """, (name, title, link))
                    conn.commit()
                except sqlite3.IntegrityError:
                    continue

        status_list.append({
            "name": name,
            "email": email_status,
            "sms": sms_status,
            "whatsapp": whatsapp_status
        })

    # Display status table
    st.subheader("Message Delivery Status")
    st.table(pd.DataFrame(status_list))
    st.success("✅ All messages processed and logged!")
