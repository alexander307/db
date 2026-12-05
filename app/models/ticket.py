from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import BigInteger, ForeignKey, String, TIMESTAMP, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TicketStatus(str, PyEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False
    )
    assigned_admin_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=True
    )
    status: Mapped[TicketStatus] = mapped_column(
        String(20),
        default=TicketStatus.OPEN,
        server_default=text("'open'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    user: Mapped["User"] = relationship()  # noqa: F821
    assigned_admin: Mapped["User"] = relationship(  # noqa: F821
        foreign_keys="Ticket.assigned_admin_id"
    )
    messages: Mapped[list["TicketMessage"]] = relationship(
        back_populates="ticket", cascade="all, delete-orphan",
        order_by="TicketMessage.created_at",
    )
    read_statuses: Mapped[list["TicketReadStatus"]] = relationship(
        back_populates="ticket", cascade="all, delete-orphan"
    )
