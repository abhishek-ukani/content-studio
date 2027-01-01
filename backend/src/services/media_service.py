"""Immutable media upload, SHA-256 integrity, and safe deletion of derived files."""

from __future__ import annotations

import hashlib
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from core.config import Settings
from core.security import resolve_safe_workspace_path

ALLOWED_MIME_BY_KIND: dict[str, set[str]] = {
    "original_photo": {"image/jpeg", "image/png", "image/webp"},
    "original_clip": {"video/mp4", "video/quicktime", "video/webm"},
    "original_audio": {
        "audio/mpeg",
        "audio/mp3",
        "audio/wav",
        "audio/x-wav",
        "audio/mp4",
        "audio/aac",
    },
}

SUBDIR_BY_KIND: dict[str, str] = {
    "original_photo": "originals/photos",
    "original_clip": "originals/clips",
    "original_audio": "originals/audio",
    "derived_preview": "derived/previews",
    "derived_export": "exports/images",
}


class MediaValidationError(ValueError):
    """Raised when an uploaded media file fails validation."""


class ImmutableMediaError(PermissionError):
    """Raised when attempting to delete or overwrite an immutable original asset."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_ext(filename: str, mime_type: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext and len(ext) <= 8:
        return ext
    return {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "video/mp4": ".mp4",
        "video/webm": ".webm",
        "audio/mpeg": ".mp3",
        "audio/wav": ".wav",
    }.get(mime_type, ".bin")


def save_uploaded_media(
    conn: sqlite3.Connection,
    settings: Settings,
    *,
    filename: str,
    mime_type: str,
    asset_kind: str,
    data: bytes,
) -> dict[str, object]:
    """Validate and persist an immutable original media file."""
    allowed = ALLOWED_MIME_BY_KIND.get(asset_kind)
    if allowed is None:
        raise MediaValidationError(f"Unsupported upload asset_kind: {asset_kind}")
    if mime_type not in allowed:
        raise MediaValidationError(
            f"Unsupported file type '{mime_type}' for {asset_kind}."
        )
    if len(data) == 0:
        raise MediaValidationError("Uploaded file is empty (0 bytes).")
    if len(data) > settings.max_upload_bytes:
        raise MediaValidationError("Uploaded file exceeds maximum allowed size.")

    asset_id = f"asset-{uuid.uuid4().hex[:12]}"
    ext = _safe_ext(filename, mime_type)
    rel_path = f"{SUBDIR_BY_KIND[asset_kind]}/{asset_id}{ext}"
    abs_path = resolve_safe_workspace_path(settings.workspace_root, rel_path)
    abs_path.parent.mkdir(parents=True, exist_ok=True)
    abs_path.write_bytes(data)

    width: int | None = None
    height: int | None = None
    if asset_kind == "original_photo":
        try:
            with Image.open(abs_path) as img:
                width, height = img.size
        except Exception as exc:
            abs_path.unlink(missing_ok=True)
            raise MediaValidationError("Corrupted or unreadable image file.") from exc

    sha256 = hashlib.sha256(data).hexdigest()
    now = _utc_now()

    with conn:
        conn.execute(
            """
            INSERT INTO media_assets (
                id, asset_kind, is_immutable, relative_path,
                mime_type, width, height, duration_ms, sha256, created_at
            ) VALUES (?, ?, 1, ?, ?, ?, ?, NULL, ?, ?)
            """,
            (asset_id, asset_kind, rel_path, mime_type, width, height, sha256, now),
        )
    return get_media_asset(conn, asset_id)


def register_derived_media(
    conn: sqlite3.Connection,
    settings: Settings,
    *,
    asset_kind: str,
    relative_path: str,
    mime_type: str,
    width: int | None = None,
    height: int | None = None,
    duration_ms: int | None = None,
) -> dict[str, object]:
    """Register a derived preview or export file (is_immutable=0)."""
    if asset_kind not in {"derived_preview", "derived_export"}:
        raise MediaValidationError(f"Invalid derived asset_kind: {asset_kind}")
    abs_path = resolve_safe_workspace_path(settings.workspace_root, relative_path)
    if not abs_path.is_file():
        raise FileNotFoundError(f"Derived file missing on disk: {relative_path}")

    sha256 = hashlib.sha256(abs_path.read_bytes()).hexdigest()
    asset_id = f"asset-{uuid.uuid4().hex[:12]}"
    now = _utc_now()

    with conn:
        conn.execute(
            """
            INSERT INTO media_assets (
                id, asset_kind, is_immutable, relative_path,
                mime_type, width, height, duration_ms, sha256, created_at
            ) VALUES (?, ?, 0, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                asset_id,
                asset_kind,
                relative_path,
                mime_type,
                width,
                height,
                duration_ms,
                sha256,
                now,
            ),
        )
    return get_media_asset(conn, asset_id)


def get_media_asset(conn: sqlite3.Connection, asset_id: str) -> dict[str, object]:
    """Fetch a single MediaAsset record by ID."""
    row = conn.execute("SELECT * FROM media_assets WHERE id = ?", (asset_id,)).fetchone()
    if row is None:
        raise KeyError(f"MediaAsset not found: {asset_id}")
    return dict(row)


def resolve_media_file(
    conn: sqlite3.Connection, settings: Settings, asset_id: str
) -> tuple[dict[str, object], Path]:
    """Return asset metadata and validated workspace file path."""
    asset = get_media_asset(conn, asset_id)
    abs_path = resolve_safe_workspace_path(settings.workspace_root, str(asset["relative_path"]))
    if not abs_path.is_file():
        raise FileNotFoundError(f"Media file missing on disk: {asset['relative_path']}")
    return asset, abs_path


def delete_derived_media(
    conn: sqlite3.Connection, settings: Settings, asset_id: str
) -> None:
    """Delete a derived asset; refuses with ImmutableMediaError for originals."""
    asset = get_media_asset(conn, asset_id)
    if int(asset["is_immutable"]) == 1:
        raise ImmutableMediaError("Original media assets are immutable and cannot be deleted.")
    abs_path = resolve_safe_workspace_path(settings.workspace_root, str(asset["relative_path"]))
    with conn:
        conn.execute("DELETE FROM media_assets WHERE id = ?", (asset_id,))
    abs_path.unlink(missing_ok=True)
