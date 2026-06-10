from __future__ import annotations

from fastapi.testclient import TestClient


def test_create_ticket_returns_ticket_id(client: TestClient) -> None:
    """POST /api/tickets should create a ticket and return its generated ID."""
    # Arrange
    payload = {
        "customer_name": "Ada Lovelace",
        "customer_email": "ada@example.com",
        "subject": "Login issue",
        "description": "Cannot sign in to the dashboard.",
        "priority": "High",
    }

    # Act
    response = client.post("/api/tickets", json=payload)

    # Assert
    assert response.status_code == 201
    assert response.json()["success"] is True
    # TODO: Assert the ticket_id format is TKT-XXX.


def test_list_tickets_supports_filters(client: TestClient) -> None:
    """GET /api/tickets should accept status, priority, and search filters."""
    # Arrange
    params = {"status": "Open", "priority": "High", "search": "login"}

    # Act
    response = client.get("/api/tickets", params=params)

    # Assert
    assert response.status_code == 200
    assert response.json()["success"] is True
    # TODO: Assert returned rows respect all supplied filters.


def test_get_ticket_returns_detail_with_notes(client: TestClient) -> None:
    """GET /api/tickets/{ticket_id} should return ticket detail plus notes."""
    # Arrange
    ticket_id = "TKT-001"

    # Act
    response = client.get(f"/api/tickets/{ticket_id}")

    # Assert
    assert response.status_code == 200
    assert response.json()["data"]["ticket_id"] == ticket_id
    # TODO: Assert notes are returned in chronological order.


def test_update_ticket_returns_not_found_for_missing_ticket(client: TestClient) -> None:
    """PUT /api/tickets/{ticket_id} should return 404 when the ticket is missing."""
    # Arrange
    ticket_id = "TKT-404"
    payload = {"status": "Closed"}

    # Act
    response = client.put(f"/api/tickets/{ticket_id}", json=payload)

    # Assert
    assert response.status_code == 404
    assert response.json()["success"] is False
    # TODO: Assert the error message is safe to show in the frontend.

