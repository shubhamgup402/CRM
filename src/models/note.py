from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class NoteCreate(BaseModel):
    note_text: str = Field(..., min_length=1)


class Note(BaseModel):
    id: int
    ticket_id: str
    note_text: str
    created_at: datetime

