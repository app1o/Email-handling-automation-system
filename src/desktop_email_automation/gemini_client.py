import httpx
from typing import Optional

from desktop_email_automation.config import GEMINI_API_KEY, GEMINI_API_URL


class GeminiClient:
    def __init__(self, api_key: Optional[str] = None, api_url: Optional[str] = None):
        self.api_key = api_key or GEMINI_API_KEY
        self.api_url = api_url or GEMINI_API_URL

        if not self.api_key:
            raise ValueError("Gemini API key is required. Set GEMINI_API_KEY in environment.")

    def generate_reply(self, prompt: str) -> str:
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 512
            }
        }
        headers = {
            "Content-Type": "application/json",
        }

        # Use API key as query parameter for Google AI API
        url = f"{self.api_url}?key={self.api_key}"

        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, json=payload, headers=headers)

            # Handle specific HTTP status codes
            if response.status_code == 429:
                # Quota exceeded
                return "I apologize, but the AI service quota has been exceeded. Please try again later or contact support to upgrade your API plan."
            elif response.status_code == 403:
                # Forbidden - likely API key issues
                return "I apologize, but there seems to be an issue with the API key configuration. Please check your API key and permissions."
            elif response.status_code >= 400:
                # Other client errors
                return f"I apologize, but there was an error communicating with the AI service (HTTP {response.status_code}). Please try again later."

            response.raise_for_status()
            data = response.json()

            # Check for API-level errors in the response
            if "error" in data:
                error_code = data["error"].get("code")
                error_message = data["error"].get("message", "")
                if error_code == 429 or "quota" in error_message.lower():
                    return "I apologize, but the AI service quota has been exceeded. Please try again later or contact support to upgrade your API plan."
                elif error_code == 403 or "permission" in error_message.lower():
                    return "I apologize, but there seems to be an issue with the API key permissions. Please check your API key configuration."
                else:
                    return f"I apologize, but there was an error with the AI service: {error_message}"

        # Parse the response from Google AI Generative Language API
        if "candidates" in data and data["candidates"]:
            candidate = data["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"]:
                for part in candidate["content"]["parts"]:
                    if "text" in part:
                        return part["text"]

        # Fallback for unexpected response format
        return "I apologize, but I was unable to generate a response at this time."
