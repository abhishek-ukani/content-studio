---

description: "Actionable, dependency-ordered task list for FoodIQ Content Studio MVP"
---

# Tasks: FoodIQ Content Studio MVP

**Input**: Design documents from `/specs/001-foodiq-mvp-studio/`
**Prerequisites**: [plan.md](file:///home/logicrays/abhishek_workspace/python/demo/FoodIQ-content-studio/content-studio/specs/001-foodiq-mvp-studio/plan.md), [spec.md](file:///home/logicrays/abhishek_workspace/python/demo/FoodIQ-content-studio/content-studio/specs/001-foodiq-mvp-studio/spec.md), [research.md](file:///home/logicrays/abhishek_workspace/python/demo/FoodIQ-content-studio/content-studio/specs/001-foodiq-mvp-studio/research.md), [data-model.md](file:///home/logicrays/abhishek_workspace/python/demo/FoodIQ-content-studio/content-studio/specs/001-foodiq-mvp-studio/data-model.md), [api-contracts.md](file:///home/logicrays/abhishek_workspace/python/demo/FoodIQ-content-studio/content-studio/specs/001-foodiq-mvp-studio/contracts/api-contracts.md)

**Organization**: Tasks are grouped by user story (`US1`–`US5`) so each story can be implemented, tested, and demonstrated independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story mapping (`[US1]` through `[US5]`)
- Every task includes exact target file paths.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize backend, frontend, and local workspace directories.

- [X] T001 Create `backend/`, `frontend/`, and `workspace/` (`db/`, `originals/photos/`, `originals/clips/`, `originals/audio/`, `derived/previews/`, `derived/crops/`, `exports/images/`, `exports/reels/`) directory structure per `plan.md`
- [X] T002 Initialize Python 3.12 project with FastAPI, Uvicorn, Pydantic v2, Pillow, CairoSVG, and pytest in `backend/pyproject.toml`
- [X] T003 [P] Initialize React 18 + TypeScript (`strict: true`) + Vite + Tailwind CSS + Vitest project in `frontend/package.json` and `frontend/tsconfig.json`
- [X] T004 [P] Configure Ruff/mypy formatting & type-check settings in `backend/pyproject.toml` and ESLint/typecheck scripts in `frontend/package.json`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core database, security, immutable media storage, provider interfaces, and API/UI shell required before any user story.

**⚠️ CRITICAL**: No user story work begins until this phase is complete.

- [X] T005 Implement workspace configuration, font discovery (`Noto Sans Gujarati`, `Noto Sans Devanagari`, `Noto Sans`), and bounded concurrency settings (`max_workers=1`) in `backend/src/core/config.py`
- [X] T006 Implement workspace-root path validation and traversal guard in `backend/src/core/security.py`
- [X] T007 Implement SQLite connection manager and versioned `.sql` migration runner in `backend/src/core/db.py`
- [X] T008 Write initial schema migration `backend/src/core/migrations/001_init.sql` defining all tables and enum/NOT NULL constraints from `data-model.md` (`BrandProfile`, `ProductItem`, `ContextProfile`, `FamilyMember`, `MediaAsset`, `StaticCreative`, `ReelProject`, `ReelShot`, `CalendarEntry`, `RenderJob`)
- [X] T009 Write seed migration `backend/src/core/migrations/002_seed_thakar_rasoi.sql` pre-populating `@thakar_rasoi` brand profile, Thali/Bhakhri/Thepla/Farsan/Chhas catalog, Ahmedabad delivery zones, and 5 `FamilyMember` profiles
- [X] T010 [P] Define replaceable `ImageProvider` and `VideoProvider` abstract interfaces in `backend/src/providers/base.py` and `ManualExternalProvider` in `backend/src/providers/manual_external.py`
- [X] T011 Implement immutable media upload, SHA-256 hashing, MIME/non-zero validation (`MediaAsset.asset_kind`, `MediaAsset.is_immutable`, `MediaAsset.sha256` per `data-model.md`), and `403` protection on original deletion in `backend/src/services/media_service.py`
- [X] T012 Implement `/api/media/upload`, `/api/media/{asset_id}/file`, and `/api/media/{asset_id}` endpoints in `backend/src/api/media.py`
- [X] T013 Create FastAPI app entrypoint bound to `127.0.0.1:8000` with CORS for local Vite dev server in `backend/src/main.py`
- [X] T014 [P] Create typed API client, navigation shell, and layout components in `frontend/src/api/client.ts` and `frontend/src/App.tsx`
- [X] T015 [P] Add foundational unit tests for path traversal guard, migrations/seeding, and media immutability (`is_immutable=1`) in `backend/tests/unit/test_foundation.py`

**Checkpoint**: Foundation ready — user story implementation can now begin.

---

## Phase 3: User Story 1 - Product & Context Bible (Priority: P1) 🎯 MVP

**Goal**: Allow family members to view, edit, and extend Thakar Rasoi's brand identity, product catalog/prices, reference photos, and reusable character/scene continuity profiles.

**Independent Test**: Launch app, view seeded `@thakar_rasoi` profile and products, add a new dish with a reference photo and Gujarati/Hindi/English text, and confirm original photo remains unmodified on disk.

### Tests for User Story 1

- [X] T016 [P] [US1] Write API integration tests for `/api/brand`, `/api/products`, `/api/context`, and `/api/members` in `backend/tests/integration/test_bible_api.py`

### Implementation for User Story 1

- [X] T017 [P] [US1] Define Pydantic request/response schemas for `BrandProfile`, `ProductItem`, `ContextProfile`, and `FamilyMember` (matching `data-model.md` fields and `ContextProfile.profile_type`) in `backend/src/api/schemas_bible.py`
- [X] T018 [US1] Implement CRUD and brand/catalog/context lookup methods in `backend/src/services/bible_service.py`
- [X] T019 [US1] Implement `/api/brand`, `/api/products`, `/api/context`, and `/api/members` routes in `backend/src/api/bible.py` and register in `backend/src/main.py`
- [X] T020 [P] [US1] Build reusable drag-and-drop `MediaUploader.tsx` component in `frontend/src/components/MediaUploader.tsx`
- [X] T021 [US1] Build `ContextBiblePage.tsx` with Brand Info, Product Catalog (trilingual fields + price/USPs), Continuity Profiles, and Family Members tabs in `frontend/src/pages/ContextBiblePage.tsx`

**Checkpoint**: User Story 1 is independently functional and testable.

---

## Phase 4: User Story 2 - 365-Day Content Calendar & Today's Queue (Priority: P1)

**Goal**: Provide a 365-day alternating content calendar and a clear "Today's Queue" dashboard with member filtering and approval-gated readiness.

**Independent Test**: Open Today's Queue, seed 365-day alternating schedule, assign an entry to Member 1, verify `ready_to_post` is blocked when linked assets are unapproved, and verify it succeeds once approved.

### Tests for User Story 2

- [X] T022 [P] [US2] Write integration tests for 365-day seeding, Today's Queue filtering, and approval gate enforcement (`CalendarEntry.status` per `data-model.md`) in `backend/tests/integration/test_calendar_api.py`

### Implementation for User Story 2

- [X] T023 [P] [US2] Define Pydantic schemas for `CalendarEntry` (`CalendarEntry.content_format`, `CalendarEntry.language`, `CalendarEntry.status` per `data-model.md`) in `backend/src/api/schemas_calendar.py`
- [X] T024 [US2] Implement 365-day alternating slot seeder (with Indian/Gujarati festival tags), Today's Queue + 7-day gap query, and approval gate check in `backend/src/services/calendar_service.py`
- [X] T025 [US2] Implement `/api/calendar/today`, `/api/calendar`, `/api/calendar/seed-year`, and `/api/calendar/{entry_id}` endpoints in `backend/src/api/calendar.py`
- [X] T026 [US2] Build `TodaysQueuePage.tsx` (member filter, today's slot card, 7-day gap warnings, status badges) in `frontend/src/pages/TodaysQueuePage.tsx`
- [X] T027 [US2] Build `CalendarPage.tsx` (month/week grid, alternating format tags, festival markers, slot editor) in `frontend/src/pages/CalendarPage.tsx`

**Checkpoint**: User Stories 1 and 2 work independently and together form the core planning MVP.

---

## Phase 5: User Story 3 - Static Creative Studio (Priority: P2)

**Goal**: Render and export reusable, trilingual (`gu`/`hi`/`en`) static posters, festival wishes, Story Highlight covers, and review cards using Pillow (`raqm`) + SVG without modifying originals.

**Independent Test**: Select `product_poster` for Kathiyawadi Thepla, enter Gujarati + English text, preview, approve, export to `exports/images/`, and verify Gujarati shaping and unmodified source photo SHA-256.

### Tests for User Story 3

- [X] T028 [P] [US3] Write unit and integration tests for Gujarati/Hindi/English `raqm` text shaping, template rendering (`1:1`, `4:5`, `9:16`), and non-destructive export in `backend/tests/integration/test_static_studio.py`

### Implementation for User Story 3

- [X] T029 [P] [US3] Create declarative SVG/layout template definitions (`product_poster`, `festival_wish`, `highlight_cover`, `review_card`) in `backend/src/services/templates/`
- [X] T030 [US3] Implement Pillow (`raqm`) + CairoSVG template renderer with safe-area text wrapping/overflow warnings and reusable transparent PNG overlay export in `backend/src/services/template_renderer.py`
- [X] T031 [US3] Implement `/api/creatives/templates`, `/api/creatives`, `/api/creatives/{id}/preview`, `/approve`, `/reject`, and `/export` (`StaticCreative.aspect_ratio`, `StaticCreative.review_status` per `data-model.md`) in `backend/src/api/creatives.py`
- [X] T032 [US3] Build `StaticStudioPage.tsx` (template picker, Thakar Rasoi product auto-fill, trilingual inputs, live preview, approve/reject/export controls) in `frontend/src/pages/StaticStudioPage.tsx`

**Checkpoint**: User Story 3 delivers daily static creative production independently.

---

## Phase 6: User Story 4 - Shot-by-Shot Reel Planner & 5-Member Tracker (Priority: P2)

**Goal**: Decompose reel ideas into ~5-second shots with auto-compiled Context Bible prompts, one-click copy + reference image download, drag-and-drop clip import, human review, and 5-member multi-day tracking.

**Independent Test**: Create a 3-shot `three_clip_montage` reel assigned to Member 1, copy Shot 1's compiled prompt, import a clip, reject with notes, re-import and approve all shots, verifying raw clips remain preserved.

### Tests for User Story 4

- [X] T033 [P] [US4] Write integration tests for prompt compilation, shot state transitions (`ReelShot.review_status` per `data-model.md`), and clip import immutability in `backend/tests/integration/test_reel_planner.py`

### Implementation for User Story 4

- [X] T034 [P] [US4] Define Pydantic schemas for `ReelProject` and `ReelShot` (`ReelProject.formula_preset`, `ReelProject.status`, `ReelShot.review_status` per `data-model.md`) in `backend/src/api/schemas_reels.py`
- [X] T035 [US4] Implement `prompt_service.py` to compile `ReelShot.compiled_prompt` from `ProductItem`, `ContextProfile`, and gesture/camera/lighting notes in `backend/src/services/prompt_service.py`
- [X] T036 [US4] Implement reel & shot CRUD, preset scaffolding (`three_clip_montage`, `one_clip_meme`, `real_photo_vfx`), clip attachment, and review endpoints (`/api/reels`, `/shots`, `/review`) in `backend/src/api/reels.py`
- [X] T037 [US4] Build `ReelPlannerPage.tsx` (member filter, shot timeline cards, one-click "Copy Prompt" + reference image download, `Waiting Credit` toggle, drag-and-drop clip import, inline video preview & Approve/Reject modal) in `frontend/src/pages/ReelPlannerPage.tsx`

**Checkpoint**: User Story 4 enables full 5-member asynchronous shot production.

---

## Phase 7: User Story 5 - Local Vertical Reel Assembler & Export (Priority: P3)

**Goal**: Assemble approved ~5-second clips into a 1080x1920 (9:16) vertical reel locally via FFmpeg with Pillow-rendered Gujarati/Hindi/English title/meme overlays, persistent bottom-center watermark, and background audio.

**Independent Test**: Assemble a reel from 3 approved ~5s MP4 clips with a 2-line title overlay, bottom-center watermark, and audio track; verify a 1080x1920 MP4 exports to `exports/reels/` and original clips are untouched.

### Tests for User Story 5

- [X] T038 [P] [US5] Write integration tests for FFmpeg reel assembly, approval-gate blocking on unapproved shots, job progress/cancellation (`RenderJob.status` per `data-model.md`), and source clip immutability in `backend/tests/integration/test_reel_assembler.py`

### Implementation for User Story 5

- [X] T039 [US5] Implement bounded single-worker FFmpeg assembler (`max_workers=1`) compositing normalized 1080x1920 clips, Pillow RGBA title/watermark PNGs, and background audio with progress & cancellation cleanup in `backend/src/services/reel_assembler.py`
- [X] T040 [US5] Implement `/api/reels/{reel_id}/assemble`, `/api/jobs/{job_id}`, and `/api/jobs/{job_id}/cancel` endpoints in `backend/src/api/jobs.py` (and `backend/src/api/reels.py`)
- [X] T041 [US5] Build `ReelAssemblerPage.tsx` (shot approval check, title/meme overlay editor, bottom-center watermark toggle, audio picker, live progress bar, cancel button, and final 9:16 preview/download) in `frontend/src/pages/ReelAssemblerPage.tsx`

**Checkpoint**: All 5 user stories are complete and independently functional.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Verification, documentation, and end-to-end validation across the full studio.

- [X] T042 [P] Add frontend component/state tests (Today's Queue, Static Studio, Reel Planner) in `frontend/src/tests/`
- [X] T043 [P] Document local setup (Python, Node, FFmpeg installation, Noto Gujarati/Devanagari fonts, and family user guide) in `README.md`
- [X] T044 Run full verification suite (`pytest`, `ruff`, `mypy`, `tsc --noEmit`, `npm test`) and execute end-to-end validation per `specs/001-foodiq-mvp-studio/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)** → **Phase 2 (Foundational)** (blocks all user stories)
- **Phase 3 (US1: Context Bible)** & **Phase 4 (US2: 365-Day Calendar)** can start immediately after Phase 2 (`US2` links to `US1` products/members when present).
- **Phase 5 (US3: Static Studio)** depends on Phase 2 + `US1` products/media.
- **Phase 6 (US4: Reel Planner)** depends on Phase 2 + `US1` products/context profiles/members.
- **Phase 7 (US5: Reel Assembler)** depends on `US4` (approved shots) and `US3`'s `template_renderer.py` (for transparent PNG title/watermark overlays).
- **Phase 8 (Polish)** runs after all desired stories are complete.

### Parallel Opportunities

- In **Phase 1**: `T003` and `T004` run in parallel with `T001`–`T002`.
- In **Phase 2**: `T010`, `T014`, `T015` can run in parallel once `T005`–`T009` are defined.
- **US3 (Static Studio)** and **US4 (Reel Planner)** can be developed in parallel after `US1` is complete.

### Suggested MVP Scope

1. **MVP Milestone 1 (Core Planning + Bible):** Phase 1 + Phase 2 + **US1** + **US2**
2. **MVP Milestone 2 (Daily Static + Shot Workflow):** Add **US3** + **US4**
3. **MVP Milestone 3 (Full End-to-End Reel Export):** Add **US5** + Phase 8
