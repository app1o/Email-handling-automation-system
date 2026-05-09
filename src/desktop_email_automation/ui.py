from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from desktop_email_automation.auth import get_credentials
from desktop_email_automation.service import AutomationService
from desktop_email_automation.storage import Storage, MessageRecord
from desktop_email_automation.gmail_client import GmailClient
from desktop_email_automation.gemini_client import GeminiClient


class RecordDialog(QDialog):
    def __init__(self, storage: Storage, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.setWindowTitle("Message Records")
        self.resize(900, 480)

        self.table = QTableWidget(self)
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Received", "Sender", "Subject", "Status", "Reply Preview"]
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.cellDoubleClicked.connect(self._show_record_details)

        layout = QVBoxLayout()
        layout.addWidget(self.table)
        self.setLayout(layout)
        self.load_records()

    def load_records(self) -> None:
        records = self.storage.get_records()
        self.table.setRowCount(len(records))

        for row_index, record in enumerate(records):
            self.table.setItem(row_index, 0, QTableWidgetItem(record.received_at or ""))
            self.table.setItem(row_index, 1, QTableWidgetItem(record.sender))
            self.table.setItem(row_index, 2, QTableWidgetItem(record.subject))
            self.table.setItem(row_index, 3, QTableWidgetItem(record.status))
            preview = (record.reply_text or "").strip().replace("\n", " ")
            self.table.setItem(row_index, 4, QTableWidgetItem(preview[:120]))

    def _show_record_details(self, row: int, column: int) -> None:
        record_id = self.table.item(row, 0).text()
        records = self.storage.get_records()
        if row >= len(records):
            return
        record = records[row]
        detail_text = (
            f"Sender: {record.sender}\n"
            f"Subject: {record.subject}\n"
            f"Received at: {record.received_at}\n"
            f"Status: {record.status}\n\n"
            f"Original message:\n{record.body or record.snippet}\n\n"
            f"Generated reply:\n{record.reply_text or '(none)'}"
        )
        QMessageBox.information(self, "Record Details", detail_text)


class MainWindow(QMainWindow):
    def __init__(
        self,
        storage: Storage,
        gemini_client: GeminiClient,
        gmail_client: GmailClient = None,
        service: AutomationService = None,
    ):
        super().__init__()
        self.setWindowTitle("Desktop Email Automation")
        self.storage = storage
        self.gmail_client = gmail_client
        self.gemini_client = gemini_client
        self.service = service
        self.record_dialog = None

        self._build_ui()
        self._restore_startup_state()

    def _build_ui(self) -> None:
        central = QWidget()
        layout = QVBoxLayout()

        self.account_label = QLabel("Gmail: Not authenticated")
        self.status_label = QLabel("Status: Stopped")
        self.status_label.setAlignment(Qt.AlignLeft)

        self.auth_button = QPushButton("Authenticate Gmail")
        self.auth_button.clicked.connect(self.authenticate_gmail)

        self.start_button = QPushButton("Start Service")
        self.start_button.clicked.connect(self.start_service)

        self.stop_button = QPushButton("Stop Service")
        self.stop_button.clicked.connect(self.stop_service)
        self.stop_button.setEnabled(False)

        self.records_button = QPushButton("Open Records")
        self.records_button.clicked.connect(self.open_records)

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.auth_button)
        buttons_layout.addWidget(self.start_button)
        buttons_layout.addWidget(self.stop_button)
        buttons_layout.addWidget(self.records_button)

        layout.addWidget(self.account_label)
        layout.addWidget(self.status_label)
        layout.addLayout(buttons_layout)
        central.setLayout(layout)
        self.setCentralWidget(central)

    def authenticate_gmail(self) -> None:
        try:
            credentials = get_credentials()
            self.gmail_client = GmailClient(credentials)
            self._update_account_label("Authenticated")
            self._update_state_labels("Gmail authenticated")
            QMessageBox.information(self, "Authentication", "Gmail account authenticated successfully.")
        except Exception as exc:
            QMessageBox.critical(self, "Authentication Error", str(exc))
            self._update_state_labels("Authentication failed")

    def start_service(self) -> None:
        if self.service and self.service.is_running():
            QMessageBox.information(self, "Service", "The automation service is already running.")
            return

        if not self.gmail_client:
            self.authenticate_gmail()
            if not self.gmail_client:
                return

        if not self.service:
            self.service = AutomationService(
                gmail_client=self.gmail_client,
                gemini_client=self.gemini_client,
                storage=self.storage,
                status_callback=self._emit_status,
            )
        self.service.start()
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self._update_state_labels("Running")

    def stop_service(self) -> None:
        if self.service:
            self.service.stop()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self._update_state_labels("Stopped")

    def open_records(self) -> None:
        if self.record_dialog is None:
            self.record_dialog = RecordDialog(self.storage, parent=self)
        self.record_dialog.load_records()
        self.record_dialog.exec()

    def _update_account_label(self, text: str) -> None:
        self.account_label.setText(f"Gmail: {text}")

    def _restore_startup_state(self) -> None:
        last_status = self.storage.get_service_status("last_status")
        if last_status:
            self._update_state_labels(f"Restored: {last_status}")
        else:
            self._update_state_labels("Ready")

    def _update_state_labels(self, status: str) -> None:
        self.status_label.setText(f"Status: {status}")

    def _emit_status(self, message: str) -> None:
        self._update_state_labels(message)
