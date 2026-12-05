from unittest.mock import MagicMock
import httpx
import pytest

from app.classifier.gemini_client import GeminiClassifier
from app.schemas import TicketCategory, TicketSeverity


def test_gemini_classifier_parses_valid_json(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_gemini_body = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": (
                                '{"category": "bug", "severity": "high", '
                                '"summary": "Checkout returns 500 error", '
                                '"suggested_action": "Assign to checkout backend team"}'
                            )
                        }
                    ]
                }
            }
        ]
    }

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = fake_gemini_body

    mock_client_instance = MagicMock()
    mock_client_instance.post.return_value = mock_response
    mock_client_instance.__enter__.return_value = mock_client_instance
    mock_client_instance.__exit__.return_value = None

    monkeypatch.setattr(httpx, "Client", lambda timeout=15.0: mock_client_instance)

    classifier = GeminiClassifier(api_key="test-key", model="gemini-3.8-flash")
    result = classifier.classify(
        raw_text="Checkout returns 500 error on submit",
        source="web_form",
    )

    assert result.category == TicketCategory.BUG
    assert result.severity == TicketSeverity.HIGH
    assert result.summary == "Checkout returns 500 error"
    assert mock_client_instance.post.called