"""Bounded single-worker FFmpeg reel assembler with progress & cancellation."""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from core.config import Settings
from core.db import get_connection
from services import bible_service, media_service
from services.template_renderer import render_reel_overlay_png


class AssemblyPreconditionError(ValueError):
    """Raised when a reel cannot be assembled (e.g. missing/unapproved shots or missing FFmpeg)."""


_EXECUTOR = ThreadPoolExecutor(max_workers=1)
_ACTIVE_PROCS: dict[str, subprocess.Popen[str]] = {}
_CANCELLED_JOBS: set[str] = set()
_LOCK = threading.Lock()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_ffmpeg_command(
    *,
    clip_paths: list[Path],
    overlay_png: Path,
    audio_path: Path | None,
    output_path: Path,
) -> list[str]:
    """Construct FFmpeg command normalizing clips to 1080x1920, overlaying PNG & mixing audio."""
    cmd: list[str] = ["ffmpeg", "-y"]
    for cp in clip_paths:
        cmd.extend(["-i", str(cp)])
    overlay_idx = len(clip_paths)
    cmd.extend(["-i", str(overlay_png)])

    audio_idx: int | None = None
    if audio_path is not None:
        audio_idx = overlay_idx + 1
        cmd.extend(["-stream_loop", "-1", "-i", str(audio_path)])

    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    for i in range(len(clip_paths)):
        filter_parts.append(
            f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
            f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps=30[v{i}]"
        )
        concat_inputs.append(f"[v{i}]")

    filter_parts.append(f"{''.join(concat_inputs)}concat=n={len(clip_paths)}:v=1:a=0[vcat]")
    filter_parts.append(f"[vcat][{overlay_idx}:v]overlay=0:0:format=auto[vout]")

    cmd.extend(["-filter_complex", ";".join(filter_parts), "-map", "[vout]"])
    if audio_idx is not None:
        cmd.extend(["-map", f"{audio_idx}:a", "-shortest", "-c:a", "aac", "-b:a", "128k"])
    else:
        cmd.extend(["-an"])

    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(output_path),
        ]
    )
    return cmd


def validate_reel_for_assembly(
    conn: sqlite3.Connection, settings: Settings, reel_id: str
) -> tuple[dict[str, object], list[Path], Path | None]:
    """Verify reel exists, all shots are approved with valid clips, and FFmpeg is available."""
    reel_row = conn.execute("SELECT * FROM reel_projects WHERE id = ?", (reel_id,)).fetchone()
    if reel_row is None:
        raise KeyError(f"ReelProject not found: {reel_id}")
    reel = dict(reel_row)

    shots = conn.execute(
        "SELECT * FROM reel_shots WHERE reel_id = ? ORDER BY shot_order ASC",
        (reel_id,),
    ).fetchall()
    if not shots:
        raise AssemblyPreconditionError("Reel has no shots to assemble.")

    unapproved = [s["shot_order"] for s in shots if s["review_status"] != "approved"]
    if unapproved:
        raise AssemblyPreconditionError(
            f"All shots must be approved before assembly. Pending/unapproved shots: {unapproved}"
        )

    clip_paths: list[Path] = []
    for s in shots:
        if not s["clip_asset_id"]:
            raise AssemblyPreconditionError(f"Shot {s['shot_order']} has no imported video clip.")
        _, path = media_service.resolve_media_file(conn, settings, str(s["clip_asset_id"]))
        clip_paths.append(path)

    audio_path: Path | None = None
    if reel["audio_asset_id"]:
        _, audio_path = media_service.resolve_media_file(
            conn, settings, str(reel["audio_asset_id"])
        )

    if shutil.which("ffmpeg") is None:
        raise AssemblyPreconditionError(
            "FFmpeg is not installed on PATH. Install ffmpeg to enable local video assembly."
        )
    return reel, clip_paths, audio_path


def _update_job(
    db_path: Path,
    job_id: str,
    *,
    status: str,
    progress_pct: int,
    error_message: str = "",
    output_asset_id: str | None = None,
) -> None:
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                """
                UPDATE render_jobs
                SET status = ?, progress_pct = ?, error_message = ?,
                    output_asset_id = COALESCE(?, output_asset_id), updated_at = ?
                WHERE id = ?
                """,
                (status, progress_pct, error_message, output_asset_id, _utc_now(), job_id),
            )
    finally:
        conn.close()


def _run_assembly_worker(
    *,
    settings: Settings,
    job_id: str,
    reel_id: str,
    clip_paths: list[Path],
    audio_path: Path | None,
    overlay_cfg: dict[str, object],
) -> None:
    temp_overlay = settings.derived_dir / "previews" / f"{job_id}_overlay.png"
    temp_out = settings.exports_dir / "reels" / f"{reel_id}_{job_id}.tmp.mp4"
    final_rel = f"exports/reels/{reel_id}_{job_id}.mp4"
    final_out = settings.workspace_root / final_rel

    try:
        _update_job(settings.db_path, job_id, status="running", progress_pct=15)
        conn = get_connection(settings.db_path)
        try:
            brand = bible_service.get_brand(conn)
        finally:
            conn.close()

        watermark = (
            f"{brand['name']} • {brand['phone_cta']}"
            if overlay_cfg.get("watermark_enabled", True)
            else ""
        )
        render_reel_overlay_png(
            title_top=str(overlay_cfg.get("title_top", "")),
            title_accent=str(overlay_cfg.get("title_accent", "")),
            lang=str(overlay_cfg.get("language", "en")),
            watermark_text=watermark,
            output_path=temp_overlay,
        )
        _update_job(settings.db_path, job_id, status="running", progress_pct=35)

        cmd = build_ffmpeg_command(
            clip_paths=clip_paths,
            overlay_png=temp_overlay,
            audio_path=audio_path,
            output_path=temp_out,
        )
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        with _LOCK:
            _ACTIVE_PROCS[job_id] = proc

        _, stderr = proc.communicate()
        with _LOCK:
            _ACTIVE_PROCS.pop(job_id, None)
            was_cancelled = job_id in _CANCELLED_JOBS
            _CANCELLED_JOBS.discard(job_id)

        if was_cancelled:
            temp_out.unlink(missing_ok=True)
            _update_job(settings.db_path, job_id, status="cancelled", progress_pct=0)
            return

        if proc.returncode != 0 or not temp_out.is_file():
            temp_out.unlink(missing_ok=True)
            _update_job(
                settings.db_path,
                job_id,
                status="failed",
                progress_pct=0,
                error_message=stderr[-400:] if stderr else "FFmpeg exited with an error.",
            )
            return

        final_out.parent.mkdir(parents=True, exist_ok=True)
        temp_out.replace(final_out)

        conn = get_connection(settings.db_path)
        try:
            asset = media_service.register_derived_media(
                conn,
                settings,
                asset_kind="derived_export",
                relative_path=final_rel,
                mime_type="video/mp4",
                width=1080,
                height=1920,
            )
            with conn:
                conn.execute(
                    "UPDATE reel_projects SET status = 'exported', "
                    "export_asset_id = ?, updated_at = ? WHERE id = ?",
                    (asset["id"], _utc_now(), reel_id),
                )
        finally:
            conn.close()

        _update_job(
            settings.db_path,
            job_id,
            status="completed",
            progress_pct=100,
            output_asset_id=str(asset["id"]),
        )
    except Exception as exc:
        temp_out.unlink(missing_ok=True)
        _update_job(
            settings.db_path,
            job_id,
            status="failed",
            progress_pct=0,
            error_message=str(exc),
        )
    finally:
        temp_overlay.unlink(missing_ok=True)


def enqueue_reel_assembly(
    conn: sqlite3.Connection, settings: Settings, reel_id: str
) -> dict[str, object]:
    """Validate preconditions and queue a bounded FFmpeg assembly job."""
    reel, clip_paths, audio_path = validate_reel_for_assembly(conn, settings, reel_id)
    overlay_cfg = json.loads(str(reel.get("overlay_config_json") or "{}"))
    job_id = f"job-{uuid.uuid4().hex[:10]}"
    now = _utc_now()

    with conn:
        conn.execute(
            """
            INSERT INTO render_jobs (
                id, job_type, target_id, status, progress_pct,
                error_message, output_asset_id, created_at, updated_at
            ) VALUES (?, 'reel_assembly', ?, 'queued', 0, '', NULL, ?, ?)
            """,
            (job_id, reel_id, now, now),
        )

    _EXECUTOR.submit(
        _run_assembly_worker,
        settings=settings,
        job_id=job_id,
        reel_id=reel_id,
        clip_paths=clip_paths,
        audio_path=audio_path,
        overlay_cfg=overlay_cfg,
    )
    row = conn.execute("SELECT * FROM render_jobs WHERE id = ?", (job_id,)).fetchone()
    assert row is not None
    return dict(row)


def cancel_job(conn: sqlite3.Connection, job_id: str) -> dict[str, object]:
    row = conn.execute("SELECT * FROM render_jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise KeyError(f"RenderJob not found: {job_id}")
    with _LOCK:
        _CANCELLED_JOBS.add(job_id)
        proc = _ACTIVE_PROCS.get(job_id)
        if proc is not None and proc.poll() is None:
            proc.terminate()
    with conn:
        conn.execute(
            "UPDATE render_jobs SET status = 'cancelled', updated_at = ? WHERE id = ?",
            (_utc_now(), job_id),
        )
    updated = conn.execute("SELECT * FROM render_jobs WHERE id = ?", (job_id,)).fetchone()
    assert updated is not None
    return dict(updated)
