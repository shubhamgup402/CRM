from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel

from src.config import get_settings, get_supabase_client
from src.models.ticket import TicketCreate, TicketUpdate
from src.utils.response import error_response, success_response
from src.utils.ticket_id import generate_ticket_id


TICKET_CREATE_FIELDS = (
    "customer_name",
    "customer_email",
    "subject",
    "description",
)
TICKET_UPDATE_FIELDS = ("status", "priority")
TICKET_LIST_COLUMNS = "ticket_id,customer_name,subject,status,priority,created_at"


def _payload_to_dict(payload: BaseModel | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(payload, BaseModel):
        return payload.model_dump(exclude_none=True)

    return dict(payload)


def _missing_required_fields(payload: Mapping[str, Any], fields: tuple[str, ...]) -> list[str]:
    return [field for field in fields if not str(payload.get(field, "")).strip()]


def _clean_search_value(search: str) -> str:
    return (
        search.strip()
        .replace("%", "")
        .replace("*", "")
        .replace(",", " ")
        .replace("(", "")
        .replace(")", "")
    )


def create_ticket(ticket: TicketCreate | Mapping[str, Any]) -> dict[str, Any]:
    try:
        settings = get_settings()
        client = get_supabase_client()
        payload = _payload_to_dict(ticket)

        missing_fields = _missing_required_fields(payload, TICKET_CREATE_FIELDS)
        if missing_fields:
            return error_response(f"Missing required fields: {', '.join(missing_fields)}")

        ticket_payload = {
            "ticket_id": generate_ticket_id(client),
            "customer_name": payload["customer_name"],
            "customer_email": str(payload["customer_email"]),
            "subject": payload["subject"],
            "description": payload["description"],
        }

        if payload.get("priority"):
            ticket_payload["priority"] = payload["priority"]

        result = client.table(settings.tickets_table).insert(ticket_payload).execute()
        created_ticket = (result.data or [None])[0]
        if not created_ticket:
            return error_response("Ticket could not be created")

        return success_response(
            {
                "ticket_id": created_ticket["ticket_id"],
                "created_at": created_ticket["created_at"],
            }
        )
    except Exception as exc:
        return error_response(str(exc))


def list_tickets(
    status: str | None = None,
    search: str | None = None,
    priority: str | None = None,
) -> dict[str, Any]:
    try:
        settings = get_settings()
        client = get_supabase_client()

        query = client.table(settings.tickets_table).select(TICKET_LIST_COLUMNS)

        if status:
            query = query.eq("status", status)

        if priority:
            query = query.eq("priority", priority)

        if search:
            cleaned_search = _clean_search_value(search)
            if cleaned_search:
                pattern = f"%{cleaned_search}%"
                query = query.or_(
                    ",".join(
                        (
                            f"ticket_id.ilike.{pattern}",
                            f"customer_name.ilike.{pattern}",
                            f"customer_email.ilike.{pattern}",
                            f"subject.ilike.{pattern}",
                            f"description.ilike.{pattern}",
                        )
                    )
                )

        result = query.order("created_at", desc=True).execute()
        return success_response(result.data or [])
    except Exception as exc:
        return error_response(str(exc))


def get_ticket(ticket_id: str) -> dict[str, Any]:
    try:
        settings = get_settings()
        client = get_supabase_client()

        ticket_result = (
            client.table(settings.tickets_table)
            .select("*")
            .eq("ticket_id", ticket_id)
            .limit(1)
            .execute()
        )
        tickets = ticket_result.data or []
        if not tickets:
            return error_response("Ticket not found")

        notes_result = (
            client.table(settings.notes_table)
            .select("id,ticket_id,note_text,created_at")
            .eq("ticket_id", ticket_id)
            .order("created_at", desc=False)
            .execute()
        )

        ticket = tickets[0]
        ticket["notes"] = notes_result.data or []
        return success_response(ticket)
    except Exception as exc:
        return error_response(str(exc))


def update_ticket(ticket_id: str, update: TicketUpdate | Mapping[str, Any]) -> dict[str, Any]:
    try:
        settings = get_settings()
        client = get_supabase_client()
        payload = _payload_to_dict(update)

        updates = {
            field: payload[field]
            for field in TICKET_UPDATE_FIELDS
            if payload.get(field) is not None
        }
        raw_note_text = payload.get("notes")
        if raw_note_text is None:
            raw_note_text = payload.get("note_text")
        note_text = str(raw_note_text).strip() if raw_note_text is not None else ""

        if not updates and not note_text:
            return error_response("No update fields provided")

        existing_result = (
            client.table(settings.tickets_table)
            .select("ticket_id,updated_at")
            .eq("ticket_id", ticket_id)
            .limit(1)
            .execute()
        )
        existing_tickets = existing_result.data or []
        if not existing_tickets:
            return error_response("Ticket not found")

        updated_ticket = existing_tickets[0]
        if updates:
            update_result = (
                client.table(settings.tickets_table)
                .update(updates)
                .eq("ticket_id", ticket_id)
                .execute()
            )
            updated_rows = update_result.data or []
            if not updated_rows:
                return error_response("Ticket could not be updated")
            updated_ticket = updated_rows[0]

        if note_text:
            note_payload = {
                "ticket_id": ticket_id,
                "note_text": note_text,
            }
            client.table(settings.notes_table).insert(note_payload).execute()

        return success_response(
            {
                "ticket_id": ticket_id,
                "updated_at": updated_ticket.get("updated_at"),
                "note_added": bool(note_text),
            }
        )
    except Exception as exc:
        return error_response(str(exc))
