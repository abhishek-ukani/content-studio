"""Integration tests for Product & Context Bible API (US1)."""

from __future__ import annotations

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


def test_bible_seeded_and_crud(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    brand = client.get("/api/brand")
    assert brand.status_code == 200
    assert brand.json()["name"] == "Thakar Rasoi"
    assert "Bopal" in brand.json()["delivery_zones"]

    products = client.get("/api/products")
    assert products.status_code == 200
    assert len(products.json()) == 5

    created = client.post(
        "/api/products",
        json={
            "name": "Khichu",
            "category": "Snacks",
            "description_gu": "ગરમાગરમ ખીચું",
            "price_label": "₹40",
            "selling_points": ["Pure groundnut oil"],
        },
    )
    assert created.status_code == 201
    assert created.json()["description_gu"] == "ગરમાગરમ ખીચું"

    ctx = client.post(
        "/api/context",
        json={
            "title": "Festive Thali Table",
            "profile_type": "scene",
            "continuity_notes": "Brass thali on wooden table with marigold petals.",
        },
    )
    assert ctx.status_code == 201
    assert ctx.json()["profile_type"] == "scene"

    members = client.get("/api/members")
    assert members.status_code == 200
    assert len(members.json()) == 5
