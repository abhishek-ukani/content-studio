# Quickstart Validation Guide: FoodIQ Content Studio MVP

**Feature**: `001-foodiq-mvp-studio` | **Date**: 2027-01-01

## 1. Prerequisites & System Dependencies

1. **Python 3.12+** and virtual environment (`backend/.venv`).
2. **Node.js 20+** (`npm`) for the React + TypeScript frontend.
3. **FFmpeg** installed on `PATH` (`ffmpeg -version`) for local video assembly.
4. **Indic Fonts & Text Shaping**:
   - System fonts: `Noto Sans Gujarati`, `Noto Sans Devanagari`, and `Noto Sans` (verified via `fc-list :lang=gu` and `fc-list :lang=hi`).
   - Pillow compiled with `raqm` / HarfBuzz / FriBidi support (`python3 -c "from PIL import features; assert features.check('raqm')"`).

## 2. Local Startup (Development)

- **Backend**:
  - Initialize SQLite database & run migrations (auto-seeds `@thakar_rasoi` brand, catalog, 5 family member profiles, and 365-day alternating calendar skeleton).
  - Start FastAPI bound to `127.0.0.1:8000`.
- **Frontend**:
  - Start Vite dev server on `http://127.0.0.1:5173` (proxying `/api` to `127.0.0.1:8000`).

## 3. End-to-End Validation Scenarios

1. **Bible & Immutable Media**:
   - Open the Product & Context Bible; confirm Thakar Rasoi's catalog (Thalis, Bhakhri, Thepla, Farsan, Masala Chhas) is present.
   - Upload a dish photo; verify `originals/photos/` stores the file and its SHA-256 hash remains unchanged after rendering.
2. **365-Day Calendar & Today's Queue**:
   - Open Today's Queue; confirm today's scheduled slot and 7-day readiness indicators appear.
   - Filter by a family member profile (e.g., Member 1).
3. **Trilingual Static Creative Export**:
   - Select the `product_poster` template for *Kathiyawadi Thepla*, add Gujarati (`નૂતન વર્ષાભિનંદન` / `ફરસાણ`) and English text, preview, approve, and export to `exports/images/`.
   - Visually verify Gujarati/Hindi ligatures render cleanly without boxes or broken vowel signs.
4. **Shot-by-Shot Reel & 5-Member Workflow**:
   - Create a 3-shot `three_clip_montage` reel, copy Shot 1's compiled prompt, import three ~5s sample MP4 clips via drag-and-drop, test rejecting and re-importing one clip, then approve all 3 shots.
5. **Local FFmpeg Reel Assembly**:
   - Add a 2-line title overlay, enable the bottom-center Thakar Rasoi logo watermark, attach an MP3/WAV audio track, and run assembly.
   - Verify a `1080x1920` MP4 exports to `exports/reels/` while all original ~5s clips in `originals/clips/` remain unmodified.
6. **Automated Test Suites**:
   - Backend: `pytest` (covers migrations, immutability, path traversal guard, approval gates, Pillow Indic rendering, and FFmpeg assembly).
   - Frontend: `npm run typecheck` (`tsc --noEmit`) and `npm test`.
