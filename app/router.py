from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.classifier.base import LLMClassifier
from app.classifier.stub import StubLLMClassifier
from app.classifier.gemini_client import GeminiClassifier
from app.database import get_db
from app.models import Ticket
from app.schemas import TicketCategory, TicketCreate, TicketResponse, TicketSeverity
from app.config import settings

router = APIRouter(tags=["tickets"])


def get_classifier() -> LLMClassifier:
    if settings.classifier_provider == "gemini":
        return GeminiClassifier(
            api_key=settings.gemini_api_key,
            model=settings.gemini_model,
        )
    return StubLLMClassifier()


@router.post("/tickets/triage", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def triage_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    classifier: LLMClassifier = Depends(get_classifier),
) -> Ticket:
    extraction = classifier.classify(raw_text=payload.raw_text, source=payload.source)

    ticket = Ticket(
        raw_text=payload.raw_text,
        source=payload.source,
        category=extraction.category,
        severity=extraction.severity,
        summary=extraction.summary,
        suggested_action=extraction.suggested_action,
        classifier_provider=classifier.provider_name,
        classifier_model=classifier.model_name,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/tickets", response_model=list[TicketResponse])
def list_tickets(
    category: TicketCategory | None = Query(default=None),
    severity: TicketSeverity | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Ticket]:
    stmt = select(Ticket).order_by(Ticket.created_at.desc())
    if category is not None:
        stmt = stmt.where(Ticket.category == category)
    if severity is not None:
        stmt = stmt.where(Ticket.severity == severity)
    return list(db.scalars(stmt).all())