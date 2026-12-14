"""
Send personalized emails to a list of contacts from a CSV file.

SETUP
1. Create contacts.csv with a header row, for example:
       name,email,company
       Alice,alice@example.com,Acme Ltd
       Bob,bob@example.com,Globex

2. Set your credentials as environment variables (never hard-code them):
       export EMAIL_ADDRESS="you@gmail.com"
       export EMAIL_PASSWORD="your-app-password"

   Gmail: turn on 2-Step Verification, then create an "App Password".
   Your normal password will not work.

3. Edit SUBJECT and BODY below. Use {name}, {company}, etc. to insert
   any column from the CSV.

4. Test first:   python send_emails.py --dry-run
   Send for real: python send_emails.py
"""

import argparse
import csv
import os
import smtplib
import ssl
import time
from email.message import EmailMessage

# ---- Settings you can change -------------------------------------------
SMTP_SERVER = "smtp.gmail.com"   # Outlook: smtp.office365.com
SMTP_PORT = 465                  # SSL port
CSV_FILE = "contacts.csv"
DELAY_SECONDS = 2                # pause between emails to avoid spam filters

SUBJECT = "Hello from {company}, {name}"
BODY = """Hi {name},

I hope you're doing well. I wanted to reach out about {company}.

Best regards,
Your Name
"""
# -------------------------------------------------------------------------


def load_contacts(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_message(sender, contact):
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = contact["email"]
    msg["Subject"] = SUBJECT.format(**contact)
    msg.set_content(BODY.format(**contact))
    # To attach a file, uncomment:
    # with open("file.pdf", "rb") as f:
    #     msg.add_attachment(f.read(), maintype="application",
    #                        subtype="pdf", filename="file.pdf")
    return msg


def main():
    parser = argparse.ArgumentParser(description="Send emails from a CSV.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print what would be sent without sending.")
    args = parser.parse_args()

    sender = os.environ.get("EMAIL_ADDRESS")
    password = os.environ.get("EMAIL_PASSWORD")
    if not args.dry_run and not (sender and password):
        raise SystemExit("Set EMAIL_ADDRESS and EMAIL_PASSWORD first.")

    contacts = load_contacts(CSV_FILE)
    print(f"Loaded {len(contacts)} contacts.")

    server = None
    if not args.dry_run:
        context = ssl.create_default_context()
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context)
        server.login(sender, password)

    sent, failed = 0, 0
    try:
        for contact in contacts:
            try:
                msg = build_message(sender or "dry-run@example.com", contact)
                if args.dry_run:
                    print(f"[DRY RUN] To: {contact['email']} | "
                          f"Subject: {msg['Subject']}")
                else:
                    server.send_message(msg)
                    print(f"Sent to {contact['email']}")
                    time.sleep(DELAY_SECONDS)
                sent += 1
            except Exception as e:
                failed += 1
                print(f"FAILED for {contact.get('email', '?')}: {e}")
    finally:
        if server:
            server.quit()

    print(f"Done. {sent} processed, {failed} failed.")


if __name__ == "__main__":
    main()
