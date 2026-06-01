"""Tool for creating Gmail drafts using the Gmail API."""

import base64
from email.message import EmailMessage
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = ["https://www.googleapis.com/auth/gmail.compose"]

CREDENTIALS_FILE = Path("credentials.json")
TOKEN_FILE = Path("token.json")


def get_gmail_service():
    """Return an authenticated Gmail API service."""
    credentials = None

    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES,
        )

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                raise FileNotFoundError(
                    "credentials.json was not found in the project root."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE),
                SCOPES,
            )

            credentials = flow.run_local_server(
                host="localhost",
                port=0,
                open_browser=True,
            )

        TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")

    return build("gmail", "v1", credentials=credentials)


def create_gmail_draft(
    recipient_email: str,
    subject: str,
    body: str,
) -> str:
    """Create a Gmail draft and return a status message."""
    if not recipient_email or not recipient_email.strip():
        return "Recipient email is missing."

    if not subject or not subject.strip():
        return "Email subject is missing."

    if not body or not body.strip():
        return "Email body is missing."

    message = EmailMessage()
    message["To"] = recipient_email.strip()
    message["Subject"] = subject.strip()
    message.set_content(body.strip())

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode("utf-8")

    draft_body = {
        "message": {
            "raw": encoded_message,
        }
    }

    service = get_gmail_service()

    draft = (
        service.users()
        .drafts()
        .create(
            userId="me",
            body=draft_body,
        )
        .execute()
    )

    draft_id = draft.get("id", "unknown")

    return (
        "✅ Gmail draft created successfully.\n\n"
        "[Open Gmail Drafts](https://mail.google.com/mail/u/0/#drafts)\n\n"
        "Please review the draft in Gmail before sending."
    )