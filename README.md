# Desktop Email Automation

A Python desktop application to automate Gmail inbox processing, generate reply content using Gemini, and persist message history locally.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
3. Ensure the Gmail OAuth client secret file is present at the repository root.
4. Run the application:
   ```bash
   python src/desktop_email_automation/main.py
   ```

## Notes

- The app uses a local SQLite database for persisted email and reply records.
- The Gmail OAuth flow creates a token file for authenticated access.
- The Gemini API integration uses a configurable endpoint via `GEMINI_API_URL`.
