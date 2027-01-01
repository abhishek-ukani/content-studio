"""Application configuration, workspace paths, font discovery, and render concurrency."""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path


def _default_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _read_dotenv_values(root: Path) -> dict[str, str]:
    """Read key=value pairs from .env files without mutating os.environ."""
    values: dict[str, str] = {}
    for env_file in (root / ".env", root / "backend" / ".env"):
        if not env_file.is_file():
            continue
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key:
                values[key] = val
    return values


@dataclass(frozen=True)
class Settings:
    """Immutable runtime settings for FoodIQ Content Studio."""

    project_root: Path
    workspace_root: Path
    db_path: Path
    originals_dir: Path
    derived_dir: Path
    exports_dir: Path
    host: str = "127.0.0.1"
    port: int = 8000
    max_render_workers: int = 1
    max_upload_bytes: int = 150 * 1024 * 1024  # 150 MB

    @classmethod
    def from_env(cls, workspace_override: Path | None = None) -> "Settings":
        root = _default_root()
        ws = (
            workspace_override.resolve()
            if workspace_override is not None
            else Path(os.environ.get("FOODIQ_WORKSPACE", root / "workspace")).resolve()
        )
        return cls(
            project_root=root,
            workspace_root=ws,
            db_path=ws / "db" / "foodiq.sqlite",
            originals_dir=ws / "originals",
            derived_dir=ws / "derived",
            exports_dir=ws / "exports",
        )

    def ensure_directories(self) -> None:
        """Create required local workspace subdirectories if missing."""
        for sub in (
            self.db_path.parent,
            self.originals_dir / "photos",
            self.originals_dir / "clips",
            self.originals_dir / "audio",
            self.derived_dir / "previews",
            self.derived_dir / "crops",
            self.exports_dir / "images",
            self.exports_dir / "reels",
        ):
            sub.mkdir(parents=True, exist_ok=True)


def discover_font_path(lang: str) -> str | None:
    """Locate an installed Noto/system TTF/OTF font for 'gu', 'hi', or 'en'."""
    families = {
        "gu": ["Noto Sans Gujarati", "Noto Serif Gujarati"],
        "hi": ["Noto Sans Devanagari", "Noto Serif Devanagari"],
        "en": ["Noto Sans", "DejaVu Sans", "Liberation Sans"],
    }.get(lang, ["Noto Sans", "DejaVu Sans"])

    for family in families:
        try:
            res = subprocess.run(
                ["fc-match", "-f", "%{file}\n", family],
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            )
            candidate = res.stdout.strip()
            if candidate and Path(candidate).is_file():
                return candidate
        except OSError:
            break

    # Fallback common Linux font paths
    fallbacks = {
        "gu": [
            "/usr/share/fonts/truetype/noto/NotoSansGujarati-Regular.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansGujarati-Regular.ttf",
        ],
        "hi": [
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf",
        ],
        "en": [
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
    }.get(lang, [])
    for path in fallbacks:
        if Path(path).is_file():
            return path
    return None
