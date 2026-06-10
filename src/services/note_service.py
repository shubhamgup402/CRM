from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel

from src.config import get_settings, get_supabase_client
from src.models.note import NoteCreate
from src.utils.response import error_response, success_response


def _payload_to_dict(payload: BaseModel | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(payload, BaseModel):
        return payload.model_dump(exclude_none=True)

    return dict(payload)


def create_note(ticket_id: str, note: NoteCreate | Mapping[str, Any] | str) -> dict[str, Any]:
    try:
        settings = get_settings()
        client = get_supabase_client()

        if isinstance(note, str):
            note_text = note.strip()
        else:
            payload = _payload_to_dict(note)
            note_text = str(payload.get("note_text", "")).strip()

        if not note_text:
            return error_response("Note text is required")

        result = (
            client.table(settings.notes_table)
            .insert({"ticket_id": ticket_id, "note_text": note_text})
            .execute()
        )
        created_note = (result.data or [None])[0]
        if not created_note:
            return error_response("Note could not be created")

        return success_response(created_note)
    except Exception as exc:
        return error_response(str(exc))


def list_notes(ticket_id: str) -> dict[str, Any]:
    try:
        settings = get_settings()
        client = get_supabase_client()

        result = (
            client.table(settings.notes_table)
            .select("id,ticket_id,note_text,created_at")
            .eq("ticket_id", ticket_id)
            .order("created_at", desc=False)
            .execute()
        )

        return success_response(result.data or [])
    except Exception as exc:
        return error_response(str(exc))

