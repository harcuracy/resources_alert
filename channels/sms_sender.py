import os
import requests
from dotenv import load_dotenv
load_dotenv()

# Environment variables (set these once)
BULKSMS_EMAIL = os.getenv("BULKSMS_EMAIL")
BULKSMS_PASSWORD = os.getenv("BULKSMS_PASSWORD")

def send_sms(student, message_text):
    """
    Send SMS via BulkSMSLive API using a pre-generated message.

    student: dict containing at least 'name' and 'phone'
    message_text: str, pre-generated SMS content
    """
    # Ensure message is not too long
    if len(message_text) > 480:
        message_text = message_text[:477] + "..."

    # Build request payload
    payload = {
        "email": BULKSMS_EMAIL,
        "password": BULKSMS_PASSWORD,
        "message": message_text,
        "sender_name": "RAlert",
        "recipients": student["phone"], 
        "forcednd": 1  
    }

    # Send SMS via BulkSMSLive
    try:
        response = requests.post("https://api.bulksmslive.com/v2/app/sms", data=payload)
        result = response.json()

        if result.get("status") == 1:
            print(f"✅ SMS sent to {student['name']} ({student['phone']}) | MsgID: {result.get('msgid')}")
        else:
            print(f"⚠️ Failed to send SMS to {student['phone']}: {result.get('msg', 'Unknown error')}")
    except Exception as e:
        print(f"❌ Error sending SMS to {student['phone']}: {e}")
