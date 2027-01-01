"""Foundational tests: path traversal guard, migrations, seeding, and media immutability."""

from __future__ import annotations

import hashlib
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

from core.config import Settings
from core.db import get_connection, run_migrations
from core.security import PathTraversalError, resolve_safe_workspace_path
from services.media_service import (
    ImmutableMediaError,
    MediaValidationError,
    delete_derived_media,
    register_derived_media,
    save_uploaded_media,
)


def _sample_png_bytes() -> bytes:
    buf = BytesIO()
    Image.new("RGB", (64, 64), color=(30, 77, 43)).save(buf, format="PNG")
    return buf.getvalue()


def test_path_traversal_guard(tmp_path: Path) -> None:
    safe = resolve_safe_workspace_path(tmp_path, "originals/photos/dish.png")
    assert safe == (tmp_path / "originals/photos/dish.png").resolve()

    with pytest.raises(PathTraversalError):
        resolve_safe_workspace_path(tmp_path, "../outside.txt")
    with pytest.raises(PathTraversalError):
        resolve_safe_workspace_path(tmp_path, "/etc/passwd")


def test_migrations_and_thakar_rasoi_seed(tmp_path: Path) -> None:
    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    applied = run_migrations(settings.db_path)
    assert "001_init.sql" in applied
    assert "002_seed_thakar_rasoi.sql" in applied

    conn = get_connection(settings.db_path)
    try:
        brand = conn.execute(
            "SELECT * FROM brand_profiles WHERE id = 'brand-thakar-rasoi'"
        ).fetchone()
        assert brand is not None
        assert brand["name"] == "Thakar Rasoi"
        assert brand["handle"] == "@thakar_rasoi"

        products = conn.execute("SELECT COUNT(*) FROM product_items").fetchone()[0]
        assert products == 5

        members = conn.execute("SELECT COUNT(*) FROM family_members").fetchone()[0]
        assert members == 5
    finally:
        conn.close()


def test_media_immutability_and_validation(tmp_path: Path) -> None:
    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    run_migrations(settings.db_path)
    conn = get_connection(settings.db_path)
    try:
        png = _sample_png_bytes()
        asset = save_uploaded_media(
            conn,
            settings,
            filename="thepla.png",
            mime_type="image/png",
            asset_kind="original_photo",
            data=png,
        )
        assert asset["is_immutable"] == 1
        assert asset["sha256"] == hashlib.sha256(png).hexdigest()

        with pytest.raises(ImmutableMediaError):
            delete_derived_media(conn, settings, str(asset["id"]))

        with pytest.raises(MediaValidationError):
            save_uploaded_media(
                conn,
                settings,
                filename="empty.png",
                mime_type="image/png",
                asset_kind="original_photo",
                data=b"",
            )

        derived_path = settings.derived_dir / "previews" / "prev.png"
        derived_path.write_bytes(png)
        derived = register_derived_media(
            conn,
            settings,
            asset_kind="derived_preview",
            relative_path="derived/previews/prev.png",
            mime_type="image/png",
            width=64,
            height=64,
        )
        assert derived["is_immutable"] == 0
        delete_derived_media(conn, settings, str(derived["id"]))
        assert not derived_path.exists()
    finally:
        conn.close()
