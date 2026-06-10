from __future__ import annotations

from typing import Any

from supabase import Client

from src.config import get_settings, get_supabase_client
from src.utils.response import error_response, success_response


def _count_tickets(client: Client, filters: dict[str, str] | None = None) -> int:
    settings = get_settings()
    query = client.table(settings.tickets_table).select("id", count="exact")

    for field, value in (filters or {}).items():
        query = query.eq(field, value)

    result = query.execute()
    if result.count is not None:
        return result.count

    return len(result.data or [])


def get_dashboard_stats() -> dict[str, Any]:
    try:
        client = get_supabase_client()

        stats = {
            "total": _count_tickets(client),
            "open": _count_tickets(client, {"status": "Open"}),
            "in_progress": _count_tickets(client, {"status": "In Progress"}),
            "closed": _count_tickets(client, {"status": "Closed"}),
            "high_priority": _count_tickets(client, {"priority": "High"}),
        }

        return success_response(stats)
    except Exception as exc:
        return error_response(str(exc))

