import sys
from pathlib import Path

# Add the parent directory to sys.path to allow package imports
current_dir = Path(__file__).resolve().parent
parent_dir = current_dir.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from PySide6.QtWidgets import QApplication

from desktop_email_automation.config import DATABASE_PATH
from desktop_email_automation.gemini_client import GeminiClient
from desktop_email_automation.service import AutomationService
from desktop_email_automation.storage import Storage
from desktop_email_automation.ui import MainWindow


def main() -> int:
    storage = Storage(str(DATABASE_PATH))
    try:
        gemini_client = GeminiClient()
    except Exception as exc:
        print(f"Gemini client initialization failed: {exc}")
        return 1

    app = QApplication(sys.argv)
    window = MainWindow(storage=storage, gemini_client=gemini_client)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
