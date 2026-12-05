from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.ticket import Ticket, TicketStatus
from app.models.ticket_message import TicketMessage
from app.models.ticket_message_attachment import TicketMessageAttachment
from app.models.ticket_read_status import TicketReadStatus
from app.schemas.ticket import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
    TicketMessageCreate,
    TicketMessageUpdate,
    TicketMessageResponse,
    TicketMessageAttachmentCreate,
    TicketMessageAttachmentResponse,
)
from app.schemas.ticket_read_status import (
    TicketReadStatusUpdate,
    TicketReadStatusResponse,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


# ── Helpers ──────────────────────────────────────────────────────────


def _ticket_to_response(ticket: Ticket) -> TicketResponse:
    return TicketResponse(
        id=ticket.id,
        user_id=ticket.user_id,
        assigned_admin_id=ticket.assigned_admin_id,
        status=ticket.status,
        created_at=ticket.created_at.isoformat() if ticket.created_at else None,
        updated_at=ticket.updated_at.isoformat() if ticket.updated_at else None,
    )


def _message_to_response(message: TicketMessage) -> TicketMessageResponse:
    return TicketMessageResponse(
        id=message.id,
        ticket_id=message.ticket_id,
        sender_id=message.sender_id,
        text=message.text,
        created_at=message.created_at.isoformat() if message.created_at else None,
        updated_at=message.updated_at.isoformat() if message.updated_at else None,
        attachments=[
            TicketMessageAttachmentResponse(
                id=att.id,
                url=att.url,
                file_size=att.file_size,
                sort_order=att.sort_order,
            )
            for att in sorted(message.attachments, key=lambda a: a.sort_order)
        ],
    )


# ═════════════════════════════════════════════════════════════════════
#  TICKETS CRUD
# ═════════════════════════════════════════════════════════════════════


@router.get("/", response_model=List[TicketResponse])
def list_tickets(
    db: Session = Depends(get_db),
    user_id: int | None = Query(None),
    status: TicketStatus | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List tickets. Admins see all; users see only their own."""
    query = db.query(Ticket)
    if user_id is not None:
        query = query.filter(Ticket.user_id == user_id)
    if status is not None:
        query = query.filter(Ticket.status == status)
    tickets = query.offset(offset).limit(limit).all()
    return [_ticket_to_response(t) for t in tickets]


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Get a ticket by ID."""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with id {ticket_id} not found")
    return _ticket_to_response(ticket)


@router.post("/", response_model=TicketResponse, status_code=201)
def create_ticket(
    data: TicketCreate,
    db: Session = Depends(get_db),
):
    """Create a new support ticket (only for regular users)."""
    db_ticket = Ticket(**data.model_dump())
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return _ticket_to_response(db_ticket)


@router.put("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    db: Session = Depends(get_db),
):
    """Update ticket status or assign an admin."""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with id {ticket_id} not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)

    db.commit()
    db.refresh(ticket)
    return _ticket_to_response(ticket)


@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Delete a ticket."""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with id {ticket_id} not found")
    db.delete(ticket)
    db.commit()
    return None


# ═════════════════════════════════════════════════════════════════════
#  TICKET MESSAGES CRUD
# ═════════════════════════════════════════════════════════════════════


@router.get("/{ticket_id}/messages/", response_model=List[TicketMessageResponse])
def list_ticket_messages(
    ticket_id: int,
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """List messages in a ticket, sorted by created_at."""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with id {ticket_id} not found")

    messages = (
        db.query(TicketMessage)
        .filter(TicketMessage.ticket_id == ticket_id)
        .order_by(TicketMessage.created_at)
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [_message_to_response(m) for m in messages]


@router.post("/{ticket_id}/messages/", response_model=TicketMessageResponse, status_code=201)
def create_ticket_message(
    ticket_id: int,
    data: TicketMessageCreate,
    db: Session = Depends(get_db),
):
    """Add a message to a ticket (user or admin)."""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with id {ticket_id} not found")

    db_message = TicketMessage(**data.model_dump(), ticket_id=ticket_id)
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return _message_to_response(db_message)


@router.put("/messages/{message_id}", response_model=TicketMessageResponse)
def update_ticket_message(
    message_id: int,
    data: TicketMessageUpdate,
    db: Session = Depends(get_db),
):
    """Update a ticket message text."""
    message = db.query(TicketMessage).filter(TicketMessage.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail=f"Message with id {message_id} not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(message, field, value)

    db.commit()
    db.refresh(message)
    return _message_to_response(message)


@router.delete("/messages/{message_id}", status_code=204)
def delete_ticket_message(message_id: int, db: Session = Depends(get_db)):
    """Delete a ticket message."""
    message = db.query(TicketMessage).filter(TicketMessage.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail=f"Message with id {message_id} not found")
    db.delete(message)
    db.commit()
    return None


# ═════════════════════════════════════════════════════════════════════
#  TICKET MESSAGE ATTACHMENTS CRUD
# ═════════════════════════════════════════════════════════════════════


@router.get("/messages/{message_id}/attachments/", response_model=List[TicketMessageAttachmentResponse])
def list_ticket_message_attachments(
    message_id: int,
    db: Session = Depends(get_db),
):
    """List attachments for a ticket message."""
    message = db.query(TicketMessage).filter(TicketMessage.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail=f"Message with id {message_id} not found")

    attachments = (
        db.query(TicketMessageAttachment)
        .filter(TicketMessageAttachment.message_id == message_id)
        .order_by(TicketMessageAttachment.sort_order)
        .all()
    )
    return attachments


@router.post("/messages/{message_id}/attachments/", response_model=TicketMessageAttachmentResponse, status_code=201)
def create_ticket_message_attachment(
    message_id: int,
    data: TicketMessageAttachmentCreate,
    db: Session = Depends(get_db),
):
    """Add an attachment to a ticket message."""
    message = db.query(TicketMessage).filter(TicketMessage.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail=f"Message with id {message_id} not found")

    db_attachment = TicketMessageAttachment(**data.model_dump(), message_id=message_id)
    db.add(db_attachment)
    db.commit()
    db.refresh(db_attachment)
    return db_attachment


@router.put("/attachments/{attachment_id}", response_model=TicketMessageAttachmentResponse)
def update_ticket_message_attachment(
    attachment_id: int,
    data: TicketMessageAttachmentCreate,
    db: Session = Depends(get_db),
):
    """Update a ticket message attachment."""
    attachment = db.query(TicketMessageAttachment).filter(TicketMessageAttachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail=f"Attachment with id {attachment_id} not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(attachment, field, value)

    db.commit()
    db.refresh(attachment)
    return attachment


@router.delete("/attachments/{attachment_id}", status_code=204)
def delete_ticket_message_attachment(attachment_id: int, db: Session = Depends(get_db)):
    """Delete a ticket message attachment."""
    attachment = db.query(TicketMessageAttachment).filter(TicketMessageAttachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail=f"Attachment with id {attachment_id} not found")
    db.delete(attachment)
    db.commit()
    return None


# ═════════════════════════════════════════════════════════════════════
#  TICKET READ STATUS
# ═════════════════════════════════════════════════════════════════════


@router.get("/{ticket_id}/read-status/", response_model=List[TicketReadStatusResponse])
def list_ticket_read_status(
    ticket_id: int,
    db: Session = Depends(get_db),
):
    """List read statuses for a ticket."""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with id {ticket_id} not found")

    statuses = (
        db.query(TicketReadStatus)
        .filter(TicketReadStatus.ticket_id == ticket_id)
        .all()
    )
    return statuses


@router.post("/{ticket_id}/read-status/", response_model=TicketReadStatusResponse)
def update_ticket_read_status(
    ticket_id: int,
    data: TicketReadStatusUpdate,
    db: Session = Depends(get_db),
):
    """Mark a ticket as read by a user."""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with id {ticket_id} not found")

    status = (
        db.query(TicketReadStatus)
        .filter(
            TicketReadStatus.ticket_id == ticket_id,
            TicketReadStatus.user_id == data.user_id,
        )
        .first()
    )

    if status:
        status.read_at = datetime.now()
    else:
        status = TicketReadStatus(
            ticket_id=ticket_id,
            user_id=data.user_id,
            read_at=datetime.now(),
        )
        db.add(status)

    db.commit()
    db.refresh(status)
    return status
