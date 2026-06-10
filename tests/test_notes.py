from __future__ import annotations

from fastapi.testclient import TestClient


def test_update_ticket_can_add_note(client: TestClient) -> None:
    """PUT /api/tickets/{ticket_id} should add a note when notes is provided."""
    # Arrange
    ticket_id = "TKT-001"
    payload = {"notes": "Followed up with the customer."}

    # Act
    response = client.put(f"/api/tickets/{ticket_id}", json=payload)

    # Assert
    assert response.status_code == 200
    assert response.json()["data"]["note_added"] is True
    # TODO: Assert the note is persisted through the note service mock.


def test_update_ticket_can_change_status_and_add_note(client: TestClient) -> None:
    """PUT /api/tickets/{ticket_id} should update status and add notes together."""
    # Arrange
    ticket_id = "TKT-001"
    payload = {
        "status": "In Progress",
        "notes": "Engineering is reviewing the issue.",
    }

    # Act
    response = client.put(f"/api/tickets/{ticket_id}", json=payload)

    # Assert
    assert response.status_code == 200
    assert response.json()["success"] is True
    # TODO: Assert updated_at changes when status changes.


def test_ticket_detail_includes_notes_array(client: TestClient) -> None:
    """GET /api/tickets/{ticket_id} should expose notes as an array."""
    # Arrange
    ticket_id = "TKT-001"

    # Act
    response = client.get(f"/api/tickets/{ticket_id}")

    # Assert
    assert response.status_code == 200
    assert isinstance(response.json()["data"]["notes"], list)
    # TODO: Assert each note has id, ticket_id, note_text, and created_at.

