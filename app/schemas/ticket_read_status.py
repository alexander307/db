from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class TicketReadStatusBase(BaseModel):
    pass


class TicketReadStatusCreate(BaseModel):
    pass


class TicketReadStatusUpdate(BaseModel):
    user_id: int


class TicketReadStatusResponse(BaseModel):
    ticket_id: int
    user_id: int
    read_at: Optional[str] = None

    model_config = {"from_attributes": True}
