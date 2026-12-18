
sorry_bot.py - sends ONE randomly chosen apology message to an email address.

Setup:
1. Turn on 2-Step Verification on your Gmail account.
2. Create an App Password: https://myaccount.google.com/apppasswords
3. Fill in the three settings below (or set them as environment variables).
4. Run:  python sorry_bot.py
"""

import os
import random
import smtplib
import ssl
from email.message import EmailMessage

# ---------- SETTINGS ----------
YOUR_GMAIL = os.getenv("SORRY_FROM", "your_email@gmail.com")
APP_PASSWORD = os.getenv("SORRY_APP_PASSWORD", "your_16_char_app_password")
SEND_TO = os.getenv("SORRY_TO", "their_email@gmail.com")
# ------------------------------

# Write these in your own words - they mean more that way.
MESSAGES = [
    "I'm sorry. I'm really sorry, and I mean it.",
    "I know I hurt you, and I am truly sorry. I mean every word.",
    "I'm so sorry. Not because I want something, but because I mean it.",
    "I'm sorry for what I did. I'd really like it if we could talk.",
    "I am sorry, truly. Whenever you're ready, I'm here to talk.",
    "I mean this: I'm sorry. I'm thinking about how I made you feel.",
]


def send_apology():
    message = random.choice(MESSAGES)

    msg = EmailMessage()
    msg["Subject"] = "I'm sorry"
    msg["From"] = YOUR_GMAIL
    msg["To"] = SEND_TO
    msg.set_content(message)

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(YOUR_GMAIL, APP_PASSWORD)
        server.send_message(msg)

    print(f"Sent: {message}")


if __name__ == "__main__":
    send_apology()