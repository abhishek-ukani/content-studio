"""Integration tests for 365-Day Calendar & Today's Queue (US2)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from core.config import Settings
from core.db import get_connection, run_migrations
from core.deps import get_settings
from main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    run_migrations(settings.db_path)
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    return TestClient(app)


def test_seed_year_and_todays_queue(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    res = client.post("/api/calendar/seed-year", json={"start_date": "2027-01-01", "days": 30})
    assert res.status_code == 200
    assert res.json()["created"] == 30

    today = client.get("/api/calendar/today?today=2027-01-01")
    assert today.status_code == 200
    data = today.json()
    assert len(data["today_entries"]) == 1
    assert data["today_entries"][0]["festival_tag"] == "New Year"
    assert data["gap_dates"] == []


def test_calendar_approval_gate(tmp_path: Path) -> None:
    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    run_migrations(settings.db_path)
    conn = get_connection(settings.db_path)
    with conn:
        conn.execute(
            """
            INSERT INTO static_creatives (
                id, template_id, aspect_ratio, slot_values_json,
                review_status, created_at, updated_at
            ) VALUES (
                'sc-1', 'product_poster', '1:1', '{}',
                'pending_review', '2027-01-01', '2027-01-01'
            )
            """
        )
    conn.close()

    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    entry = client.post(
        "/api/calendar",
        json={
            "scheduled_date": "2027-01-02",
            "content_format": "static_poster",
            "static_creative_id": "sc-1",
        },
    ).json()

    blocked = client.patch(f"/api/calendar/{entry['id']}", json={"status": "ready_to_post"})
    assert blocked.status_code == 409

    conn = get_connection(settings.db_path)
    with conn:
        conn.execute("UPDATE static_creatives SET review_status = 'approved' WHERE id = 'sc-1'")
    conn.close()

    allowed = client.patch(f"/api/calendar/{entry['id']}", json={"status": "ready_to_post"})
    assert allowed.status_code == 200
    assert allowed.json()["status"] == "ready_to_post"
