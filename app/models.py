from sqlalchemy import DateTime, Enum as SQLEnum, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone
import uuid

from app.database import Base
from app.schemas import TicketCategory, TicketSeverity


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    category: Mapped[TicketCategory] = mapped_column(SQLEnum(TicketCategory), nullable=False)
    severity: Mapped[TicketSeverity] = mapped_column(SQLEnum(TicketSeverity), nullable=False)
    summary: Mapped[str] = mapped_column(String(300), nullable=False)
    suggested_action: Mapped[str] = mapped_column(String(500), nullable=False)
    classifier_provider: Mapped[str] = mapped_column(String(32), nullable=False)
    classifier_model: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )