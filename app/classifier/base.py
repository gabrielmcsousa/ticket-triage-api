from abc import ABC, abstractmethod
from app.schemas import TriageExtraction


class LLMClassifier(ABC):
    provider_name: str
    model_name: str

    @abstractmethod
    def classify(self, raw_text: str, source: str | None = None) -> TriageExtraction:
        """Extract category, severity, summary, and suggested action from ticket text."""