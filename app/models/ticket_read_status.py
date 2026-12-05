from datetime import datetime
from sqlalchemy import BigInteger, ForeignKey, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TicketReadStatus(Base):
    __tablename__ = "ticket_read_status"

    ticket_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tickets.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    read_at: Mapped[datetime | None] = mapped_column(TIMESTAMP, nullable=True)

    # Relationship
    ticket: Mapped["Ticket"] = relationship(back_populates="read_statuses")
