import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CLIENT_SECRETS_FILE = Path(os.getenv("GMAIL_CLIENT_SECRETS", ROOT_DIR / "client_secret_765868473761-adi0nuhum1mb3enk8roips2q9tbo3qq2.apps.googleusercontent.com.json"))
TOKEN_PATH = Path(os.getenv("TOKEN_PATH", DATA_DIR / "token.json"))
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", DATA_DIR / "email_automation.db"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_API_URL = os.getenv("GEMINI_API_URL", "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent")

SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
]
