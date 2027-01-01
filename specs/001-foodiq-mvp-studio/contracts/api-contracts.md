# API & Service Contracts: FoodIQ Content Studio MVP

**Base URL**: `http://127.0.0.1:8000/api` | **Content-Type**: `application/json` (or `multipart/form-data` for media uploads)

## 1. Product & Context Bible (`/brand`, `/products`, `/context`, `/members`)

- `GET /api/brand` — Return active `BrandProfile` (seeded with Thakar Rasoi).
- `PUT /api/brand` — Update brand info, colors, delivery zones, CTA, or logo reference.
- `GET /api/products` — List all `ProductItem` entries (filterable by `category`, `is_active`).
- `POST /api/products` — Create a new product item.
- `PUT /api/products/{product_id}` — Update product details, pricing, or trilingual descriptions.
- `GET /api/context` — List `ContextProfile` entries (characters, scenes, style guides).
- `POST /api/context` — Create a reusable continuity profile.
- `GET /api/members` / `POST /api/members` — List or configure the ~5 lightweight `FamilyMember` profiles.

## 2. Immutable Media Management (`/media`)

- `POST /api/media/upload` (`multipart/form-data`: `file`, `asset_kind`) — Validates MIME type, file size, and non-zero bytes; computes `sha256`; saves under `originals/{photos|clips|audio}/` with UUID-prefixed filename; returns `MediaAsset`.
- `GET /api/media/{asset_id}/file` — Streams the media file safely (validated against workspace root).
- `DELETE /api/media/{asset_id}` — Allowed **only** when `is_immutable == 0` (derived previews/exports) and `confirm=true`; returns `403` for immutable originals.

## 3. 365-Day Calendar & Today's Queue (`/calendar`)

- `GET /api/calendar/today?member_id=...` — Returns today's scheduled `CalendarEntry` items, active shots due for the member, and any gaps in the next 7 days.
- `GET /api/calendar?start=YYYY-MM-DD&end=YYYY-MM-DD` — Returns calendar entries for the date range.
- `POST /api/calendar/seed-year` — Populates alternating daily slots + Gujarati/Indian festival markers for a 365-day range without overwriting existing entries.
- `POST /api/calendar` / `PATCH /api/calendar/{entry_id}` — Create or update entry status, format, assigned member, caption, or linked creative/reel. Enforces approval gate before setting `status = "ready_to_post"`.

## 4. Static Creative Studio (`/creatives`)

- `GET /api/creatives/templates` — Lists available Pillow/SVG templates (`product_poster`, `festival_wish`, `highlight_cover`, `review_card`) and their configurable slots.
- `POST /api/creatives` — Save a static creative configuration.
- `POST /api/creatives/{creative_id}/preview` — Renders a non-destructive preview image (`derived/previews/`).
- `POST /api/creatives/{creative_id}/approve` / `POST /api/creatives/{creative_id}/reject` — Human-in-the-loop review state transition.
- `POST /api/creatives/{creative_id}/export` — Renders final `1:1`, `4:5`, or `9:16` PNG/JPEG to `exports/images/`.

## 5. Shot-by-Shot Reel Planner & Local Assembler (`/reels`, `/jobs`)

- `GET /api/reels` / `POST /api/reels` — List or create a `ReelProject` (optionally from a preset: `three_clip_montage`, `one_clip_meme`, `real_photo_vfx`).
- `POST /api/reels/{reel_id}/shots` — Add a ~5s `ReelShot`; auto-compiles `compiled_prompt` by merging product/context continuity notes + gesture/camera/lighting details.
- `PATCH /api/reels/{reel_id}/shots/{shot_id}` — Update shot notes, status (`waiting_credit`), or attach imported `clip_asset_id` (auto-sets `review_status = 'pending_review'`).
- `POST /api/reels/{reel_id}/shots/{shot_id}/review` — Body: `{ "decision": "approved" | "rejected", "notes": "..." }`.
- `POST /api/reels/{reel_id}/assemble` — Validates all shots are `approved`; enqueues a bounded `reel_assembly` job (`RenderJob`) to merge clips + Pillow/SVG overlay + bottom-center watermark + audio into `exports/reels/` (`1080x1920`).
- `GET /api/jobs/{job_id}` — Poll rendering progress (`0-100%`), status, and output `MediaAsset` ID.
- `POST /api/jobs/{job_id}/cancel` — Cancels a running FFmpeg job and cleans up partial temp files.
