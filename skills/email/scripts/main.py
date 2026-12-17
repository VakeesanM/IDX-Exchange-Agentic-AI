import os
import smtplib
import ssl
from email.message import EmailMessage
from dotenv import load_dotenv
import sys

load_dotenv()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465  

SENDER = os.environ.get("EMAIL_ADDRESS")
PASSWORD = os.environ.get("EMAIL_PASSWORD") 


def create_email(subject, body):
    msg = EmailMessage()
    msg["From"] = SENDER
    msg["To"] = SENDER
    msg["Subject"] = subject
    msg.set_content(body)
    return msg


def send_email(msg):
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context, timeout=30) as server:
        server.login(SENDER, PASSWORD)
        server.send_message(msg)


if __name__ == "__main__":
    if not SENDER or not PASSWORD:
        raise SystemExit("Set the EMAIL_ADDRESS and EMAIL_PASSWORD environment variables first.")

    subject = sys.argv[1]
    body = sys.argv[2]

    email = create_email(subject,body)

    try:
        send_email(email)
        print("Email sent.")
    except (smtplib.SMTPException, OSError) as error:
        print(f"Could not send email: {error}")