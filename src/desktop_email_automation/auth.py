import pickle
from pathlib import Path
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

from desktop_email_automation.config import CLIENT_SECRETS_FILE, SCOPES, TOKEN_PATH


def get_credentials():
    if not CLIENT_SECRETS_FILE.exists():
        raise FileNotFoundError(
            f"Google OAuth client secrets file not found: {CLIENT_SECRETS_FILE}"
        )

    creds = None
    if TOKEN_PATH.exists():
        try:
            with open(TOKEN_PATH, "rb") as token_file:
                creds = pickle.load(token_file)
        except Exception:
            creds = None

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_PATH, "wb") as token_file:
            pickle.dump(creds, token_file)
        return creds

    flow = InstalledAppFlow.from_client_secrets_file(
        str(CLIENT_SECRETS_FILE), SCOPES
    )
    creds = flow.run_local_server(port=0)
    with open(TOKEN_PATH, "wb") as token_file:
        pickle.dump(creds, token_file)
    return creds
