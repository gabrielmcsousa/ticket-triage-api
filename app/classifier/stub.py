from app.classifier.base import LLMClassifier
from app.schemas import TicketCategory, TicketSeverity, TriageExtraction


class StubLLMClassifier(LLMClassifier):
    provider_name = "stub"
    model_name = "deterministic-rules-v1"

    def classify(self, raw_text: str, source: str | None = None) -> TriageExtraction:
        normalized = raw_text.lower()

        if any(word in normalized for word in ("invoice", "charge", "billing", "refund")):
            category = TicketCategory.BILLING
        elif any(word in normalized for word in ("login", "password", "permission", "access", "auth")):
            category = TicketCategory.ACCESS
        elif any(word in normalized for word in ("feature", "request", "would love", "enhancement")):
            category = TicketCategory.FEATURE_REQUEST
        elif any(word in normalized for word in ("error", "bug", "crash", "500", "exception", "traceback")):
            category = TicketCategory.BUG
        else:
            category = TicketCategory.OTHER

        if any(word in normalized for word in ("down", "outage", "data loss", "security", "critical")):
            severity = TicketSeverity.CRITICAL
        elif category in (TicketCategory.BUG, TicketCategory.ACCESS):
            severity = TicketSeverity.HIGH
        elif category == TicketCategory.BILLING:
            severity = TicketSeverity.MEDIUM
        else:
            severity = TicketSeverity.LOW

        cleaned = " ".join(raw_text.strip().split())
        summary = cleaned[:140] + ("..." if len(cleaned) > 140 else "")
        suggested_action = f"Route {category.value} ticket ({severity.value}) to support/engineering queue."

        return TriageExtraction(
            category=category,
            severity=severity,
            summary=summary,
            suggested_action=suggested_action,
        )