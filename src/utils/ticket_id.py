from __future__ import annotations

from typing import Any

from supabase import Client

from src.config import get_settings


TICKET_PREFIX = "TKT-"
TICKET_SUFFIX_WIDTH = 3


def _extract_suffix(ticket_id: str) -> int:
    if not ticket_id.startswith(TICKET_PREFIX):
        return 0

    suffix = ticket_id.removeprefix(TICKET_PREFIX)
    if not suffix.isdigit():
        return 0

    return int(suffix)


def _suffix_from_rpc_payload(payload: Any) -> int:
    if payload is None:
        return 0

    if isinstance(payload, int):
        return payload

    if isinstance(payload, list) and payload:
        first_item = payload[0]
        if isinstance(first_item, int):
            return first_item
        if isinstance(first_item, dict):
            for value in first_item.values():
                if isinstance(value, int):
                    return value
                if isinstance(value, str) and value.isdigit():
                    return int(value)

    if isinstance(payload, dict):
        for value in payload.values():
            if isinstance(value, int):
                return value
            if isinstance(value, str) and value.isdigit():
                return int(value)

    return 0


def _query_max_suffix(client: Client) -> int:
    settings = get_settings()
    result = client.rpc(settings.ticket_suffix_rpc).execute()
    return _suffix_from_rpc_payload(result.data)


def _fallback_query_max_suffix(client: Client) -> int:
    settings = get_settings()
    result = client.table(settings.tickets_table).select("ticket_id").execute()
    ticket_ids = [row.get("ticket_id", "") for row in result.data or []]
    return max((_extract_suffix(ticket_id) for ticket_id in ticket_ids), default=0)


def generate_ticket_id(client: Client) -> str:
    try:
        max_suffix = _query_max_suffix(client)
    except Exception:
        max_suffix = _fallback_query_max_suffix(client)

    next_suffix = max_suffix + 1
    return f"{TICKET_PREFIX}{next_suffix:0{TICKET_SUFFIX_WIDTH}d}"

