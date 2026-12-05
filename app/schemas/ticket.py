from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from app.models.ticket import TicketStatus


class TicketMessageAttachmentBase(BaseModel):
    url: str = Field(..., max_length=1000)
    file_size: int = Field(..., gt=0, le=10485760)  # max 10 MB
    sort_order: int = Field(default=0)


class TicketMessageAttachmentCreate(TicketMessageAttachmentBase):
    pass


class TicketMessageAttachmentResponse(TicketMessageAttachmentBase):
    id: int

    model_config = {"from_attributes": True}


class TicketMessageBase(BaseModel):
    text: Optional[str] = Field(None, max_length=5000)


class TicketMessageCreate(TicketMessageBase):
    pass


class TicketMessageUpdate(BaseModel):
    text: Optional[str] = Field(None, max_length=5000)


class TicketMessageResponse(TicketMessageBase):
    id: int
    ticket_id: int
    sender_id: int
    created_at: str
    updated_at: str
    attachments: list[TicketMessageAttachmentResponse] = []

    model_config = {"from_attributes": True}


class TicketBase(BaseModel):
    pass


class TicketCreate(TicketBase):
    pass


class TicketUpdate(BaseModel):
    status: Optional[TicketStatus] = None
    assigned_admin_id: Optional[int] = None


class TicketResponse(TicketBase):
    id: int
    user_id: int
    assigned_admin_id: Optional[int] = None
    status: TicketStatus
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}
