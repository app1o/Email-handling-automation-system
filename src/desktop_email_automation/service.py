import threading
import time
from typing import Callable, Optional

from desktop_email_automation.gmail_client import GmailClient
from desktop_email_automation.gemini_client import GeminiClient
from desktop_email_automation.storage import Storage


StatusCallback = Callable[[str], None]


class AutomationService:
    def __init__(
        self,
        gmail_client: GmailClient,
        gemini_client: GeminiClient,
        storage: Storage,
        status_callback: Optional[StatusCallback] = None,
        poll_interval: int = 30,
    ):
        self.gmail_client = gmail_client
        self.gemini_client = gemini_client
        self.storage = storage
        self.status_callback = status_callback
        self.poll_interval = poll_interval
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._running = False

    def start(self) -> None:
        if self._running:
            self._emit_status("Service is already running")
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self._running = True
        self._emit_status("Service started")

    def stop(self) -> None:
        if not self._running:
            self._emit_status("Service is not running")
            return
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=5.0)
        self._running = False
        self._emit_status("Service stopped")

    def is_running(self) -> bool:
        return self._running

    def _run(self) -> None:
        self._emit_status("Automation loop started")
        while not self._stop_event.is_set():
            try:
                self.process_unread_messages()
            except Exception as exc:
                self._emit_status(f"Error processing messages: {exc}")
            if self._stop_event.wait(self.poll_interval):
                break
        self._running = False
        self._emit_status("Automation loop stopped")

    def process_unread_messages(self) -> None:
        messages = self.gmail_client.list_unread_messages()
        if not messages:
            self._emit_status("No unread messages found")
            return

        for message_ref in messages:
            message_id = message_ref.get("id")
            if not message_id:
                continue
            if self.storage.is_message_processed(message_id):
                continue

            detail = self.gmail_client.get_message(message_id)
            parsed = self.gmail_client.parse_message(detail)
            if not parsed.get("sender"):
                self._emit_status("Skipping message without a valid sender")
                continue

            prompt = (
                "Compose a polite email reply to the following message and just give me the reply and nothing else ,no extra work just the reply to,my name is Apple: "
                f"Original subject: {parsed.get('subject')}\n"
                f"Original sender: {parsed.get('sender')}\n\n"
                f"Message: {parsed.get('body') or parsed.get('snippet')}"
            )
            self._emit_status(f"Generating reply for {parsed.get('subject')}")
            reply_text = self.gemini_client.generate_reply(prompt)
            print(reply_text)
            if not reply_text:
                self._emit_status("Reply generation returned empty text")
                continue

            subject = parsed.get("subject") or "(No subject)"
            if not subject.lower().startswith("re:"):
                subject = f"Re: {subject}"

            self.gmail_client.send_message(
                parsed["sender"], subject, reply_text, thread_id=parsed.get("threadId")
            )
            self.gmail_client.mark_as_read(message_id)
            self.storage.save_message_record(parsed, reply_text, "sent")
            self.storage.save_service_status("last_processed_message", message_id)
            self._emit_status(f"Processed message from {parsed.get('sender')}")

    def _emit_status(self, message: str) -> None:
        if self.status_callback:
            self.status_callback(message)
        self.storage.save_service_status("last_status", message)
