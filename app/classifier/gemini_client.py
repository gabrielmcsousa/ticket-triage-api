import json
import httpx

from app.classifier.base import LLMClassifier
from app.schemas import TriageExtraction
from fastapi import HTTPException, status


class GeminiClassifier(LLMClassifier):
    provider_name = "gemini"

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.8-flash",
        timeout_seconds: float = 45.0,
    ) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY must be set when CLASSIFIER_PROVIDER=gemini")
        self.api_key = api_key
        self.model_name = model
        self.timeout_seconds = timeout_seconds

    def classify(self, raw_text: str, source: str | None = None) -> TriageExtraction:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model_name}:generateContent"
        )
        prompt = (
            "Classify the support ticket and return ONLY a valid JSON object "
            "with exact keys: category, severity, summary, suggested_action.\n"
            "Allowed category values: bug, billing, feature_request, access, other.\n"
            "Allowed severity values: low, medium, high, critical.\n"
            "Constraints: summary (5-300 chars), suggested_action (5-500 chars).\n\n"
            f"Source: {source or 'unknown'}\n"
            f"Ticket:\n{raw_text}"
        )

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "maxOutputTokens": 300,
                "thinkingConfig": {"thinkingLevel": "MINIMAL"},
            },
        }
        headers = {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
        except httpx.TimeoutException as exc:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="Classifier request timed out while waiting for Gemini response.",
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gemini API returned status {exc.response.status_code}.",
            ) from exc

        raw_json_text = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(raw_json_text)
        return TriageExtraction.model_validate(parsed)