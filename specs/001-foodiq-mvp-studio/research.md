# Phase 0 Research: FoodIQ Content Studio MVP

**Feature**: `001-foodiq-mvp-studio` | **Date**: 2027-01-01

## 1. Backend Framework & Local Database

- **Decision**: Python 3.12 + **FastAPI** (with Uvicorn bound to `127.0.0.1`) and **SQLite** using Python's built-in `sqlite3` with a lightweight versioned SQL migration runner.
- **Rationale**:
  - FastAPI provides automatic OpenAPI schemas, Pydantic v2 request/response validation, and native `StreamingResponse`/SSE or polling endpoints for rendering job progress.
  - `sqlite3` with explicit SQL migrations (`001_init.sql`, `002_seed_thakar_rasoi.sql`, etc.) keeps dependencies minimal, avoids ORM overhead, and is trivial to back up as a single file.
- **Alternatives Considered**:
  - *Django*: Heavier than needed for a local single-workstation studio with a React SPA.
  - *SQLAlchemy + Alembic*: Viable, but adds abstraction overhead for ~10 straightforward relational tables in MVP.

## 2. Trilingual Image Rendering (Gujarati, Hindi, English)

- **Decision**: **Pillow** (with `libraqm` / HarfBuzz / FriBidi enabled) + **SVG** (`cairosvg` or `resvg-py` for vector badges/frames/ribbons) using locally installed/bundled Noto fonts (`Noto Sans Gujarati`, `Noto Sans Devanagari`, `Noto Sans`).
- **Rationale**:
  - Workstation verification confirmed `Noto Sans Gujarati`, `Noto Serif Gujarati`, `Noto Sans Devanagari`, and `Noto Serif Devanagari` are already installed on the host Linux system.
  - Indic scripts (Gujarati and Devanagari) require complex text shaping (conjuncts, matras/vowel signs); Pillow with `raqm` (`features.check("raqm")`) handles complex shaping reliably when paired with Noto fonts.
  - Rendering SVG vector elements (brand borders, ribbons, highlight rings, badges) and compositing real food photos + shaped text via Pillow gives crisp, deterministic outputs across `1:1`, `4:5`, and `9:16` aspect ratios.
- **Alternatives Considered**:
  - *Headless browser (Playwright/HTML-to-PNG)*: High memory footprint on a 16 GB RAM workstation and heavier startup cost.
  - *Raw Pillow without `raqm`*: Breaks Gujarati and Devanagari vowel ligatures; rejected.

## 3. Local Video Assembly & Text Overlays (FFmpeg)

- **Decision**: **FFmpeg** invoked via bounded `subprocess` worker (`max_workers=1` default) using Pillow-rendered transparent RGBA PNG overlays for titles, meme hooks, and the persistent bottom-center logo watermark.
- **Rationale**:
  - FFmpeg's `drawtext` filter varies in HarfBuzz/libass support across builds and makes multi-line styled typography (e.g., thin wide-tracked white `HAPPY` + bold yellow `NEW YEAR`) awkward.
  - Rendering the title/meme card and watermark as transparent `1080x1920` RGBA PNGs via our **same Pillow/Indic-shaping engine** and compositing them with FFmpeg `overlay` guarantees 100% identical Gujarati/Hindi/English typography across static images and reels.
  - Bounding video assembly to 1 concurrent job respects the 16 GB RAM / 4 GB VRAM workstation constraint and supports clean cancellation via process termination and temp-file cleanup.
- **Alternatives Considered**:
  - *MoviePy*: Wraps FFmpeg with higher memory overhead and slower filter-graph control.
  - *Cloud video editors (e.g., VEED.io free tier)*: Adds permanent watermarks and caps exports at 720p.

## 4. Provider Independence & Hybrid AI Workflow

- **Decision**: Define abstract `ImageProvider` and `VideoProvider` adapter interfaces in `backend/src/providers/base.py`, with `ManualExternalProvider` (structured prompt + reference-image packager + drag-and-drop import) as the active MVP implementation.
- **Rationale**:
  - Satisfies **Constitution Principle II (Hybrid AI Workflow)** and **Principle III (Provider Independence)** while honoring **Principle I (Zero Mandatory Subscription Cost)** and **Principle XII (No Premature Complexity)**.
  - Future optional official APIs or lightweight local generators can implement the same adapter interface without changing domain models or UI flows.
- **Alternatives Considered**:
  - *Hardcoding external APIs in MVP*: Violates zero-cost principle and adds unnecessary API key/billing complexity.

## 5. Frontend Architecture

- **Decision**: **React 18 + TypeScript** (`strict: true`) with **Vite** and **Tailwind CSS**, communicating with FastAPI over `http://127.0.0.1:8000/api`.
- **Rationale**:
  - Clean component separation (`Today's Queue`, `365-Day Calendar`, `Context Bible`, `Static Studio`, `Reel Planner`, `Reel Assembler`), fast local dev/build, and strong type safety across API contracts.
- **Alternatives Considered**:
  - *Server-rendered Jinja templates*: Less fluid for interactive drag-and-drop shot slots, live template previews, and calendar filtering.
