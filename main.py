# main.py
import sqlite3
from langchain_core.output_parsers import StrOutputParser
from channels.email_sender import send_email
from channels.sms_sender import send_sms
from channels.whatsapp_sender import send_whatsapp
from llm.model import get_groq_llm
from utils.loader import load_students
from prompt import email_chain, whatsapp_chain, sms_chain, ranking_chain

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


def send_messages_for_students(students):
    """
    Send resources to each student in the list.
    Each student is a dict: {"name", "email", "phone", "interests", "department"}
    """
    for student in students:
        name = student["name"]
        interests = student["interests"]

        # Fetch unsent resources (up to 10 per interest)
        resources = []
        for interest in interests:
            cursor.execute("""
                SELECT title, link FROM serp_results
                WHERE category=? AND link NOT IN (
                    SELECT resource_link FROM sent_resources WHERE student_name=?
                )
                LIMIT 10
            """, (interest, name))
            resources += cursor.fetchall()

        if not resources:
            print(f"No new resources for {name}")
            continue

        # Prepare text for LLM ranking
        resources_text = "\n".join([f"{r[0]} ({r[1]})" for r in resources])
        interests_text = ", ".join(interests)

        # LLM picks top 2 resources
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
        send_email(student, message_email)
        send_sms(student, message_sms)
        send_whatsapp(student['name'], student['phone'], message_whatsapp)

        # Log sent resources to prevent duplicates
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

    print("✅ Messages generated, emails sent, and resources logged!")


if __name__ == "__main__":
    students = load_students("students.csv")
    send_messages_for_students(students)
    conn.close()
