from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


TicketStatus = Literal["Open", "In Progress", "Closed"]
TicketPriority = Literal["Low", "Medium", "High"]


class TicketBase(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=120)
    customer_email: EmailStr
    subject: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)


class TicketCreate(TicketBase):
    priority: TicketPriority = "Medium"


class TicketUpdate(BaseModel):
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    notes: str | None = Field(default=None, min_length=1)


class TicketSummary(BaseModel):
    ticket_id: str
    customer_name: str
    subject: str
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime


class Ticket(TicketBase):
    id: int
    ticket_id: str
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime
    updated_at: datetime


class TicketDetail(Ticket):
    notes: list[dict] = Field(default_factory=list)

