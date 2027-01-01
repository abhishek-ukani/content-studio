# Implementation Plan: FoodIQ Content Studio MVP

**Branch**: `001-foodiq-mvp-studio` | **Date**: 2027-01-01 | **Spec**: [spec.md](file:///home/logicrays/abhishek_workspace/python/demo/FoodIQ-content-studio/content-studio/specs/001-foodiq-mvp-studio/spec.md)

**Input**: Feature specification from `/specs/001-foodiq-mvp-studio/spec.md`

## Summary

Build the local-first **FoodIQ Content Studio MVP** (pre-seeded with `@thakar_rasoi`'s brand, catalog, delivery areas, and trilingual Gujarati/Hindi/English workflow) using a **Python 3.12 + FastAPI + SQLite** backend and a **React + TypeScript** frontend. Static creatives (product posters, festival wishes, Story Highlight covers, review cards) are rendered via **Pillow (with `raqm`/HarfBuzz Indic shaping) + SVG**, and ~5-second shot-based reels are assembled locally via **FFmpeg** with Pillow-rendered transparent overlays, persistent bottom-center watermark, and bounded worker concurrency.

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5.x + React 18 (frontend)

**Primary Dependencies**: FastAPI, Uvicorn, Pydantic v2, Pillow (`raqm`/HarfBuzz), CairoSVG/SVG templates, FFmpeg CLI (system), Vite, Tailwind CSS

**Storage**: Local SQLite (`workspace/db/foodiq.sqlite`) with versioned `.sql` migrations + structured local filesystem (`workspace/originals/`, `workspace/derived/`, `workspace/exports/`)

**Testing**: `pytest` (backend unit/integration, Indic rendering, FFmpeg assembly, immutability & path-guard tests); `tsc --noEmit` + Vitest/React Testing Library (frontend)

**Target Platform**: Linux desktop workstation (16 GB RAM, NVIDIA 4 GB VRAM; also portable to Windows/macOS with Python + Node + FFmpeg)

**Project Type**: Local web application (`backend/` + `frontend/` + `workspace/`)

**Performance Goals**: Static creative preview/export in < 2 seconds; 15-second 1080x1920 reel assembly from three ~5s clips without memory spikes or UI blocking

**Constraints**: Zero mandatory paid APIs/subscriptions; `127.0.0.1` localhost binding; bounded render concurrency (`max_workers=1` for FFmpeg); no mandatory large local AI models; immutable original media; Gujarati/Hindi/English script accuracy

**Scale/Scope**: Single family team (~5 member profiles), 365-day calendar, ~10–100 products, ~5–10 renders/day

## Constitution Check

*GATE: Checked against Constitution v1.1.0 before Phase 0 and re-verified after Phase 1 design.*

| Principle / Standard | Compliance Status | How Satisfied in Design |
| :--- | :--- | :--- |
| **I. Zero Mandatory Subscription Cost** | PASS | 100% FOSS stack; manual external AI workflow (`ManualExternalProvider`) requires $0. |
| **II. Hybrid AI Workflow** | PASS | Supports structured prompt copy + reference image export + drag-and-drop import, with adapter interface ready for optional future APIs/local tools. |
| **III. Provider Independence** | PASS | `ImageProvider` and `VideoProvider` interfaces in `backend/src/providers/base.py` decouple generation from core services. |
| **IV. Human-in-the-Loop** | PASS | `review_status` enforced on `StaticCreative` and `ReelShot`; approval gate blocks `ready_to_post` and reel assembly if unapproved. |
| **V. Local-First Architecture** | PASS | All SQLite data and `workspace/` media operate locally offline. |
| **VI. Resource Efficiency** | PASS | No local ML models loaded; FFmpeg assembly bounded to `max_workers=1`. |
| **VII. Modular Architecture** | PASS | Clean separation: `bible_service`, `calendar_service`, `prompt_service`, `template_renderer`, `reel_assembler`, `media_service`, `providers/`. |
| **VIII. Reusable Creative Templates** | PASS | Declarative Pillow/SVG templates (`product_poster`, `festival_wish`, `highlight_cover`, `review_card`) separate layout from slot content. |
| **IX. Multilingual Support** | PASS | UTF-8 end-to-end; Pillow `raqm`/HarfBuzz + `Noto Sans Gujarati` / `Noto Sans Devanagari` for both static images and FFmpeg PNG overlays. |
| **X. Media Preservation** | PASS | `originals/` files marked `is_immutable=1` with SHA-256 verification; `DELETE` returns `403` on originals. |
| **XI. Quality and Testing** | PASS | `pytest` + `tsc` + Vitest gates planned across services, invariants, and UI. |
| **XII. No Premature Complexity** | PASS | Lightweight `sqlite3` + `.sql` migrations, single-worker async jobs, no Redis/Celery/cloud infra. |
| **XIII. Context-Preserving, Shot-Based Production** | PASS | `ContextProfile` + `ProductItem` automatically compile into `ReelShot.compiled_prompt` (~5s shots). |
| **XIV. Daily Cadence & Multi-Member Collaboration** | PASS | 365-day `CalendarEntry` table, Today's Queue, and `FamilyMember` filtering/tracking. |
| **Security & UX** | PASS | `127.0.0.1` binding, workspace-root path validation, explicit delete confirmation, non-technical family UI. |

**Post-Design Re-Check**: All Phase 1 artifacts (`data-model.md`, `contracts/api-contracts.md`, `quickstart.md`) preserve every gate above with zero violations. Note: `ffmpeg` is not yet installed on the host machine and is documented as a required setup prerequisite in `quickstart.md`.

## Project Structure

### Documentation (this feature)

```text
specs/001-foodiq-mvp-studio/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── api-contracts.md # Phase 1 REST & job contracts
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
backend/
├── pyproject.toml
├── src/
│   ├── main.py                  # FastAPI app entrypoint (127.0.0.1:8000)
│   ├── core/
│   │   ├── config.py            # Workspace paths, font paths, concurrency limits
│   │   ├── db.py                # SQLite connection & migration runner
│   │   ├── security.py          # Workspace-root path traversal guard
│   │   └── migrations/
│   │       ├── 001_init.sql
│   │       └── 002_seed_thakar_rasoi.sql
│   ├── providers/
│   │   ├── base.py              # ImageProvider & VideoProvider abstract interfaces
│   │   └── manual_external.py   # Prompt/reference packager for free web tools
│   ├── services/
│   │   ├── bible_service.py     # Brand, products, context profiles, members
│   │   ├── media_service.py     # Immutable upload, SHA-256, safe deletion of derived files
│   │   ├── calendar_service.py  # 365-day seeding, Today's Queue, approval gate
│   │   ├── prompt_service.py    # Shot prompt compiler (Product + Context + Gesture)
│   │   ├── template_renderer.py # Pillow (raqm) + SVG static & overlay renderer
│   │   └── reel_assembler.py    # Bounded FFmpeg worker, progress & cancellation
│   └── api/
│       ├── bible.py
│       ├── media.py
│       ├── calendar.py
│       ├── creatives.py
│       ├── reels.py
│       └── jobs.py
└── tests/
    ├── unit/
    └── integration/

frontend/
├── package.json
├── tsconfig.json                # strict: true
├── vite.config.ts
└── src/
    ├── api/                     # Typed API client & hooks
    ├── components/              # Reusable UI cards, media uploader, status badges
    ├── pages/
    │   ├── TodaysQueuePage.tsx
    │   ├── CalendarPage.tsx
    │   ├── ContextBiblePage.tsx
    │   ├── StaticStudioPage.tsx
    │   ├── ReelPlannerPage.tsx
    │   └── ReelAssemblerPage.tsx
    └── tests/

workspace/                       # Local runtime data (gitignored media/db)
├── db/
├── originals/
│   ├── photos/
│   ├── clips/
│   └── audio/
├── derived/
│   ├── previews/
│   └── crops/
└── exports/
    ├── images/
    └── reels/
```

**Structure Decision**: Web application split (`backend/` + `frontend/` + `workspace/`) matching the Constitution's Python backend, React + TypeScript frontend, and portable local workspace layout.

## Complexity Tracking

No Constitution violations — Complexity Tracking table is not required.
