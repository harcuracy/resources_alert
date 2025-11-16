# whatsapp_sender.py
import os
import requests
from dotenv import load_dotenv
from utils.loader import load_students
from utils.constant import DATA_PATH  

load_dotenv()

WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")


def sanitize_text(text: str) -> str:
    """
    Flatten text for WhatsApp template compliance:
    - Remove newlines and tabs
    - Collapse multiple spaces into one
    """
    return " ".join(text.replace("\n", " ").replace("\t", " ").split())


def send_whatsapp(student_name, phone_number, resources_text):
    """
    Sends WhatsApp template with student's name and resource list.
    """
    resources_text = sanitize_text(resources_text)

    url = f"https://graph.facebook.com/v17.0/{WHATSAPP_PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": phone_number,
        "type": "template",
        "template": {
            "name": "resource_alert_system_2",
            "language": {"code": "en"},
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": student_name},    
                        {"type": "text", "text": resources_text}    
                    ]
                }
            ]
        }
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            print(f"✅ WhatsApp sent to {student_name} ({phone_number})")
        else:
            print(f"❌ Failed to send WhatsApp to {student_name}: {response.text}")
    except Exception as e:
        print(f"❌ Exception sending WhatsApp to {student_name}: {e}")


def send_resources_alert(csv_file=DATA_PATH):
    """
    Loops through students and sends WhatsApp notifications.
    Each student dict must have 'name', 'phone', and 'resources_text'.
    """
    students = load_students(csv_file)

    for student in students:
        resources_text = student.get("resources_text")
        if not resources_text:
            print(f"⚠️ No resources for {student['name']}")
            continue
        send_whatsapp(student['name'], student['phone'], resources_text)


if __name__ == "__main__":
    send_resources_alert()
