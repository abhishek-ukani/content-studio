"""Integration tests for Shot-by-Shot Reel Planner & 5-Member Tracker (US4)."""

from __future__ import annotations

import hashlib
from pathlib import Path

from fastapi.testclient import TestClient

from core.config import Settings
from core.db import run_migrations
from core.deps import get_settings
from main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    run_migrations(settings.db_path)
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    return TestClient(app)


def test_shot_prompt_compilation_and_review_flow(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    reel = client.post(
        "/api/reels",
        json={
            "title": "Bhakhri Morning Reel",
            "formula_preset": "three_clip_montage",
            "idea_script": "Show crisp Bhakhri with Aathela Marcha in morning sunlight",
            "assigned_member_id": "member-1",
        },
    )
    assert reel.status_code == 201
    reel_data = reel.json()
    assert len(reel_data["shots"]) == 3

    # Add a product+context-linked shot
    shot = client.post(
        f"/api/reels/{reel_data['id']}/shots",
        json={
            "shot_order": 4,
            "target_duration_sec": 5,
            "product_id": "prod-bhakhri",
            "context_profile_id": "ctx-home-kitchen",
            "action_gesture_notes": "Close-up of hands breaking crisp Bhakhri with steam rising",
        },
    )
    assert shot.status_code == 201
    prompt = shot.json()["compiled_prompt"]
    assert "Kathiyawadi Bhakhri" in prompt
    assert "Warm Gujarati Home Kitchen" in prompt
    assert "breaking crisp Bhakhri" in prompt

    # Mark waiting_credit
    waiting = client.patch(
        f"/api/reels/{reel_data['id']}/shots/{shot.json()['id']}",
        json={"review_status": "waiting_credit"},
    )
    assert waiting.status_code == 200
    assert waiting.json()["review_status"] == "waiting_credit"

    # Import immutable clip
    clip_bytes = b"fake-mp4-stream-0001"
    clip_sha = hashlib.sha256(clip_bytes).hexdigest()
    up = client.post(
        "/api/media/upload",
        files={"file": ("shot4.mp4", clip_bytes, "video/mp4")},
        data={"asset_kind": "original_clip"},
    )
    assert up.status_code == 200
    clip_id = up.json()["id"]

    attached = client.patch(
        f"/api/reels/{reel_data['id']}/shots/{shot.json()['id']}",
        json={"clip_asset_id": clip_id},
    )
    assert attached.status_code == 200
    assert attached.json()["review_status"] == "pending_review"

    rejected = client.post(
        f"/api/reels/{reel_data['id']}/shots/{shot.json()['id']}/review",
        json={"decision": "rejected", "notes": "Hand gesture too fast"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["review_status"] == "rejected"

    approved = client.post(
        f"/api/reels/{reel_data['id']}/shots/{shot.json()['id']}/review",
        json={"decision": "approved", "notes": "Looks great"},
    )
    assert approved.status_code == 200
    assert approved.json()["review_status"] == "approved"

    # Original clip remains untouched
    orig = tmp_path / up.json()["relative_path"]
    assert hashlib.sha256(orig.read_bytes()).hexdigest() == clip_sha
