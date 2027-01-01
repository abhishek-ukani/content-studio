"""Integration tests for Static Creative Studio (US3): Indic shaping & non-destructive export."""

from __future__ import annotations

import hashlib
from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, features

from core.config import Settings
from core.db import run_migrations
from core.deps import get_settings
from main import create_app


def _sample_dish_png() -> bytes:
    buf = BytesIO()
    Image.new("RGB", (400, 300), color=(184, 74, 47)).save(buf, format="PNG")
    return buf.getvalue()


def test_trilingual_static_creative_and_immutability(tmp_path: Path) -> None:
    assert features.check("raqm") is True

    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    run_migrations(settings.db_path)
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    dish_bytes = _sample_dish_png()
    original_sha = hashlib.sha256(dish_bytes).hexdigest()
    upload = client.post(
        "/api/media/upload",
        files={"file": ("thepla.png", dish_bytes, "image/png")},
        data={"asset_kind": "original_photo"},
    )
    assert upload.status_code == 200
    src_asset = upload.json()

    created = client.post(
        "/api/creatives",
        json={
            "template_id": "product_poster",
            "aspect_ratio": "4:5",
            "product_id": "prod-thepla",
            "source_asset_id": src_asset["id"],
            "slot_values": {
                "language": "gu",
                "headline": "કાઠિયાવાડી થેપલા — નૂતન વર્ષાભિનંદન",
                "subheadline": "શુદ્ધ ઘરે બનાવેલા થેપલા • घर जैसा स्वाद",
                "price_label": "₹15 / pc | ₹500 / 1 kg",
                "cta_text": "WhatsApp: 9265832715",
            },
        },
    )
    assert created.status_code == 201
    cid = created.json()["id"]

    preview = client.post(f"/api/creatives/{cid}/preview")
    assert preview.status_code == 200
    assert preview.json()["asset"]["width"] == 1080
    assert preview.json()["asset"]["height"] == 1350

    approved = client.post(f"/api/creatives/{cid}/approve")
    assert approved.status_code == 200

    exported = client.post(f"/api/creatives/{cid}/export")
    assert exported.status_code == 200
    export_path = settings.workspace_root / exported.json()["asset"]["relative_path"]
    assert export_path.is_file()

    # Verify original photo bytes are untouched
    orig_path = settings.workspace_root / src_asset["relative_path"]
    assert hashlib.sha256(orig_path.read_bytes()).hexdigest() == original_sha


def test_compile_static_prompt_and_attach_generated_banner(tmp_path: Path) -> None:
    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    run_migrations(settings.db_path)
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    guide_res = client.get("/api/creatives/project-guide")
    assert guide_res.status_code == 200
    assert "Thakar Rasoi" in guide_res.json()["guide"]
    assert "35-40% clean empty/negative space" in guide_res.json()["guide"]

    created = client.post(
        "/api/creatives",
        json={
            "template_id": "festival_wish",
            "aspect_ratio": "4:5",
            "product_id": "prod-thepla",
            "source_asset_id": None,
            "slot_values": {
                "language": "en",
                "headline": "Happy New Year",
                "creative_direction": "Modern clean New Year wish banner",
            },
        },
    )
    assert created.status_code == 201
    cid = created.json()["id"]

    # Upload a brand logo and set it on brand profile
    logo_upload = client.post(
        "/api/media/upload",
        files={"file": ("logo.png", _sample_dish_png(), "image/png")},
        data={"asset_kind": "original_photo"},
    )
    assert logo_upload.status_code == 200
    logo_asset = logo_upload.json()
    client.put("/api/brand", json={"logo_asset_id": logo_asset["id"]})

    gen_bytes = _sample_dish_png()
    upload = client.post(
        "/api/media/upload",
        files={"file": ("ai_banner.png", gen_bytes, "image/png")},
        data={"asset_kind": "original_photo"},
    )
    assert upload.status_code == 200
    gen_asset = upload.json()

    attached = client.post(
        f"/api/creatives/{cid}/attach-generated",
        json={"asset_id": gen_asset["id"], "overlay_logo": True, "logo_position": "top_left"},
    )
    assert attached.status_code == 200
    assert attached.json()["asset"]["asset_kind"] == "derived_export"

    approved = client.post(f"/api/creatives/{cid}/approve")
    assert approved.status_code == 200
    assert approved.json()["review_status"] == "approved"
