# FoodIQ Content Studio

Local-first, zero-subscription-cost social media content production workspace for **FoodIQ / Thakar Rasoi** (`@thakar_rasoi`).

## Workflow (Chat-First + Local Assembly)

1. **Ideate & Script in Chat:** Pick a viral/Instagram reference angle and lock the beat-by-beat script.
2. **Character & Scene Images:** Generate consistent character reference(s) and scene start-frame images.
3. **Detailed Shot Prompts:** Craft ~5-second shot prompts with body movement, gestures, background details, and camera motion for free external tools (e.g., Google Flow / Veo).
4. **Local Assembly & Export:** Render Gujarati/Hindi/English overlays (Pillow + SVG) and stitch approved clips + audio locally into 1080×1920 vertical `.mp4` reels (FFmpeg) with zero watermark.

## Prerequisites

- **Python 3.12+**
- **FFmpeg** on `PATH` (`sudo apt install ffmpeg` on Ubuntu/Debian) for 9:16 vertical reel assembly
- **Indic Fonts & Shaping**:
  - `Noto Sans Gujarati`, `Noto Sans Devanagari`, `Noto Sans`
  - Pillow `raqm` / HarfBuzz support (`python3 -c "from PIL import features; assert features.check('raqm')"`)

## Local Python Setup & Verification

```bash
cd content-studio/backend
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"

# Run tests & lint
.venv/bin/pytest -v
.venv/bin/ruff check src tests
```
