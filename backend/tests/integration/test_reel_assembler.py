"""Tests for FFmpeg Reel Assembler (US5): approval gate, filter graph, overlay, and cancellation."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from core.config import Settings
from core.db import run_migrations
from core.deps import get_settings
from main import create_app
from services.reel_assembler import build_ffmpeg_command
from services.template_renderer import render_reel_overlay_png


def test_build_ffmpeg_command_and_overlay_png(tmp_path: Path) -> None:
    overlay = render_reel_overlay_png(
        title_top="HAPPY",
        title_accent="નૂતન વર્ષાભિનંદન",
        lang="gu",
        watermark_text="Thakar Rasoi • 9265832715",
        output_path=tmp_path / "overlay.png",
    )
    assert overlay.is_file()

    cmd = build_ffmpeg_command(
        clip_paths=[tmp_path / "c1.mp4", tmp_path / "c2.mp4", tmp_path / "c3.mp4"],
        overlay_png=overlay,
        audio_path=tmp_path / "bg.mp3",
        output_path=tmp_path / "out.mp4",
    )
    joined = " ".join(cmd)
    assert "scale=1080:1920" in joined
    assert "concat=n=3:v=1:a=0" in joined
    assert "[3:v]overlay=0:0" in joined
    assert "-map 4:a" in joined


def test_assemble_blocked_when_shots_unapproved(tmp_path: Path) -> None:
    settings = Settings.from_env(workspace_override=tmp_path)
    settings.ensure_directories()
    run_migrations(settings.db_path)
    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    reel = client.post(
        "/api/reels",
        json={"title": "Unapproved Reel", "formula_preset": "three_clip_montage"},
    ).json()

    blocked = client.post(f"/api/reels/{reel['id']}/assemble")
    assert blocked.status_code == 409
    assert "approved" in blocked.json()["detail"].lower()
