import base64
import email
from email.mime.text import MIMEText
from email.utils import parseaddr
from typing import Dict, List, Optional

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.credentials import Credentials


class GmailClient:
    def __init__(self, credentials: Credentials):
        self.service = build("gmail", "v1", credentials=credentials, cache_discovery=False)

    def list_unread_messages(self, max_results: int = 50) -> List[Dict]:
        try:
            response = self.service.users().messages().list(
                userId="me",
                q="is:unread",
                maxResults=max_results,
            ).execute()
            return response.get("messages", [])
        except HttpError as exc:
            raise RuntimeError(f"Failed to list unread messages: {exc}") from exc

    def get_message(self, message_id: str) -> Dict:
        try:
            message = (
                self.service.users()
                .messages()
                .get(userId="me", id=message_id, format="full")
                .execute()
            )
            return {
                "id": message.get("id"),
                "threadId": message.get("threadId"),
                "snippet": message.get("snippet", ""),
                "internalDate": message.get("internalDate"),
                "payload": message.get("payload", {}),
                "headers": self._extract_headers(message.get("payload", {})),
            }
        except HttpError as exc:
            raise RuntimeError(f"Failed to fetch message {message_id}: {exc}") from exc

    def send_message(
        self,
        recipient: str,
        subject: str,
        body: str,
        thread_id: Optional[str] = None,
    ) -> Dict:
        raw_message = self._create_message(recipient, subject, body, thread_id)
        payload = {"raw": raw_message}
        if thread_id:
            payload["threadId"] = thread_id
        try:
            return (
                self.service.users()
                .messages()
                .send(userId="me", body=payload)
                .execute()
            )
        except HttpError as exc:
            raise RuntimeError(f"Failed to send message: {exc}") from exc

    def mark_as_read(self, message_id: str) -> None:
        try:
            self.service.users().messages().modify(
                userId="me",
                id=message_id,
                body={"removeLabelIds": ["UNREAD"]},
            ).execute()
        except HttpError as exc:
            raise RuntimeError(f"Failed to mark message as read: {exc}") from exc

    def _create_message(
        self,
        to_address: str,
        subject: str,
        body_text: str,
        thread_id: Optional[str] = None,
    ) -> str:
        message = MIMEText(body_text)
        _, recipient_email = parseaddr(to_address)
        message["To"] = recipient_email or to_address
        message["Subject"] = subject
        if thread_id:
            message["In-Reply-To"] = thread_id
        raw_bytes = base64.urlsafe_b64encode(message.as_bytes())
        return raw_bytes.decode()

    def _extract_headers(self, payload: Dict) -> Dict[str, str]:
        headers = {}
        for header in payload.get("headers", []):
            headers[header.get("name", "")] = header.get("value", "")
        return headers

    def extract_body(self, payload: Dict) -> str:
        if payload.get("body", {}).get("data"):
            return self._decode_body(payload["body"]["data"])
        for part in payload.get("parts", []) or []:
            if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
                return self._decode_body(part["body"]["data"])
        return ""

    def _decode_body(self, data: str) -> str:
        body_bytes = base64.urlsafe_b64decode(data + "==")
        return body_bytes.decode("utf-8", errors="replace")

    def parse_message(self, message_data: Dict) -> Dict:
        headers = message_data.get("headers", {})
        body = self.extract_body(message_data.get("payload", {}))
        return {
            "id": message_data.get("id"),
            "threadId": message_data.get("threadId"),
            "sender": headers.get("From", ""),
            "recipient": headers.get("To", ""),
            "subject": headers.get("Subject", "(No subject)"),
            "snippet": message_data.get("snippet", ""),
            "body": body,
            "received_at": message_data.get("internalDate"),
        }
