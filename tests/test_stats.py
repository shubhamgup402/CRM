from __future__ import annotations

from fastapi.testclient import TestClient


def test_get_stats_returns_dashboard_counts(client: TestClient) -> None:
    """GET /api/stats should return all dashboard counters."""
    # Arrange
    expected_keys = {"total", "open", "in_progress", "closed", "high_priority"}

    # Act
    response = client.get("/api/stats")

    # Assert
    assert response.status_code == 200
    assert expected_keys.issubset(response.json()["data"].keys())
    # TODO: Assert counts match seeded Supabase rows.


def test_get_stats_uses_standard_response_shape(client: TestClient) -> None:
    """GET /api/stats should use the shared success/data/error shape."""
    # Arrange
    expected_keys = {"success", "data", "error"}

    # Act
    response = client.get("/api/stats")

    # Assert
    assert response.status_code == 200
    assert set(response.json().keys()) == expected_keys
    # TODO: Assert error remains null on success.


def test_get_stats_counts_high_priority_tickets(client: TestClient) -> None:
    """GET /api/stats should include a high_priority count."""
    # Arrange
    high_priority_key = "high_priority"

    # Act
    response = client.get("/api/stats")

    # Assert
    assert response.status_code == 200
    assert high_priority_key in response.json()["data"]
    # TODO: Assert high_priority only counts tickets where priority is High.

