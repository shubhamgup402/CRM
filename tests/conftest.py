from __future__ import annotations

import importlib
import sys
import types
from typing import Any

import pytest
from fastapi.testclient import TestClient

from src.utils.response import error_response, success_response


try:
    import supabase  # noqa: F401
except ModuleNotFoundError:
    supabase_stub = types.ModuleType("supabase")

    class MockSupabaseClient:
        pass

    def create_client(_url: str, _key: str) -> MockSupabaseClient:
        return MockSupabaseClient()

    supabase_stub.Client = MockSupabaseClient
    supabase_stub.create_client = create_client
    sys.modules["supabase"] = supabase_stub


@pytest.fixture
def mock_supabase_response() -> dict[str, Any]:
    return {
        "created_ticket": {
            "ticket_id": "TKT-001",
            "created_at": "2026-06-10T00:00:00Z",
        },
        "ticket_summary": {
            "ticket_id": "TKT-001",
            "customer_name": "Ada Lovelace",
            "subject": "Login issue",
            "status": "Open",
            "priority": "High",
            "created_at": "2026-06-10T00:00:00Z",
        },
        "ticket_detail": {
            "id": 1,
            "ticket_id": "TKT-001",
            "customer_name": "Ada Lovelace",
            "customer_email": "ada@example.com",
            "subject": "Login issue",
            "description": "Cannot sign in to the dashboard.",
            "status": "Open",
            "priority": "High",
            "created_at": "2026-06-10T00:00:00Z",
            "updated_at": "2026-06-10T00:00:00Z",
            "notes": [
                {
                    "id": 1,
                    "ticket_id": "TKT-001",
                    "note_text": "Customer confirmed the issue.",
                    "created_at": "2026-06-10T00:05:00Z",
                }
            ],
        },
        "updated_ticket": {
            "ticket_id": "TKT-001",
            "updated_at": "2026-06-10T00:10:00Z",
            "note_added": True,
        },
        "stats": {
            "total": 1,
            "open": 1,
            "in_progress": 0,
            "closed": 0,
            "high_priority": 1,
        },
    }


@pytest.fixture(autouse=True)
def test_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Support CRM Test")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("API_PREFIX", "/api")
    monkeypatch.setenv("ALLOWED_ORIGINS", "http://testserver")
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "test-key")
    monkeypatch.setenv("SUPABASE_TICKETS_TABLE", "tickets")
    monkeypatch.setenv("SUPABASE_NOTES_TABLE", "notes")
    monkeypatch.setenv("SUPABASE_TICKET_SUFFIX_RPC", "get_max_ticket_suffix")

    from src import config

    config.get_settings.cache_clear()
    config.get_supabase_client.cache_clear()


@pytest.fixture
def mock_services(
    monkeypatch: pytest.MonkeyPatch,
    mock_supabase_response: dict[str, Any],
) -> None:
    from src.services import note_service, stats_service, ticket_service

    def fake_create_ticket(_ticket: Any) -> dict[str, Any]:
        return success_response(mock_supabase_response["created_ticket"])

    def fake_list_tickets(
        status: str | None = None,
        search: str | None = None,
        priority: str | None = None,
    ) -> dict[str, Any]:
        ticket = dict(mock_supabase_response["ticket_summary"])
        if status:
            ticket["status"] = status
        if priority:
            ticket["priority"] = priority
        if search:
            ticket["subject"] = f"{ticket['subject']} searched"
        return success_response([ticket])

    def fake_get_ticket(ticket_id: str) -> dict[str, Any]:
        if ticket_id == "TKT-404":
            return error_response("Ticket not found")
        ticket = dict(mock_supabase_response["ticket_detail"])
        ticket["ticket_id"] = ticket_id
        return success_response(ticket)

    def fake_update_ticket(ticket_id: str, _ticket: Any) -> dict[str, Any]:
        if ticket_id == "TKT-404":
            return error_response("Ticket not found")
        updated_ticket = dict(mock_supabase_response["updated_ticket"])
        updated_ticket["ticket_id"] = ticket_id
        return success_response(updated_ticket)

    def fake_create_note(ticket_id: str, _note: Any) -> dict[str, Any]:
        note = dict(mock_supabase_response["ticket_detail"]["notes"][0])
        note["ticket_id"] = ticket_id
        return success_response(note)

    def fake_list_notes(ticket_id: str) -> dict[str, Any]:
        notes = [dict(note) for note in mock_supabase_response["ticket_detail"]["notes"]]
        for note in notes:
            note["ticket_id"] = ticket_id
        return success_response(notes)

    monkeypatch.setattr(ticket_service, "create_ticket", fake_create_ticket)
    monkeypatch.setattr(ticket_service, "list_tickets", fake_list_tickets)
    monkeypatch.setattr(ticket_service, "get_ticket", fake_get_ticket)
    monkeypatch.setattr(ticket_service, "update_ticket", fake_update_ticket)
    monkeypatch.setattr(note_service, "create_note", fake_create_note)
    monkeypatch.setattr(note_service, "list_notes", fake_list_notes)
    monkeypatch.setattr(
        stats_service,
        "get_dashboard_stats",
        lambda: success_response(mock_supabase_response["stats"]),
    )


@pytest.fixture
def client(mock_services: None) -> TestClient:
    if "src.main" in sys.modules:
        main = importlib.reload(sys.modules["src.main"])
    else:
        main = importlib.import_module("src.main")

    with TestClient(main.app) as test_client:
        yield test_client
