from database.db import Base
from sqlalchemy import JSON, DateTime, Float, ForeignKey, String, Text, func
from datetime import datetime
from sqlalchemy.orm import mapped_column,Mapped
import uuid



class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    # email
    subject: Mapped[str] = mapped_column(String(450))
    body: Mapped[str] = mapped_column(Text)

    # classification
    category: Mapped[str] = mapped_column(String(50))
    urgency: Mapped[str] = mapped_column(String(50))
    confidence: Mapped[float] = mapped_column(Float)
    classifier_reason: Mapped[str] = mapped_column(Text)

    # draft
    draft_reply: Mapped[str | None] = mapped_column(Text, nullable=True)
    cited_chunk_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # action
    action: Mapped[str] = mapped_column(String(50))
    action_reason: Mapped[str] = mapped_column(String(250))
    status: Mapped[str] = mapped_column(String(50), default="new")

    # when was it created?
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tickets.id"))
    event: Mapped[str] = mapped_column(String(50))
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    final_reply: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_note: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
