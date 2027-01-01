# Data Model: FoodIQ Content Studio MVP

**Feature**: `001-foodiq-mvp-studio` | **Date**: 2027-01-01 | **Storage**: SQLite (`workspace/db/foodiq.sqlite`)

## 1. Entity Overview & Relationships

```text
BrandProfile (1)
 ├──< ProductItem (N) ──< MediaAsset (reference photos)
 ├──< ContextProfile (N) (characters, scenes, continuity notes)
 ├──< FamilyMember (N) (~5 local member profiles)
 ├──< StaticCreative (N) ──> MediaAsset (derived export)
 ├──< ReelProject (N)
 │     ├──< ReelShot (N) ──> MediaAsset (reference image, imported clip)
 │     └──> MediaAsset (final assembled 9:16 export)
 └──< CalendarEntry (365-day slots) ──> StaticCreative | ReelProject
```

## 2. Entity Definitions

### `brand_profiles`
- `id` (TEXT PK)
- `name` (TEXT NOT NULL) — e.g., `"Thakar Rasoi"`
- `handle` (TEXT) — e.g., `"@thakar_rasoi"`
- `tagline` (TEXT) — e.g., `"ghar se dil tak"`
- `phone_cta` (TEXT) — e.g., `"9265832715"`
- `location` (TEXT) — e.g., `"Ahmedabad, Gujarat"`
- `delivery_zones_json` (TEXT) — JSON array of delivery areas
- `colors_json` (TEXT) — JSON object (`bg_cream`, `primary_green`, `accent_terracotta`, `earth_brown`)
- `logo_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `updated_at` (TEXT ISO-8601)

### `product_items`
- `id` (TEXT PK)
- `brand_id` (TEXT FK -> `brand_profiles.id`)
- `name` (TEXT NOT NULL) — e.g., `"Kathiyawadi Thepla"`
- `category` (TEXT NOT NULL) — e.g., `"Daily Thali"`, `"Staples"`, `"Farsan"`, `"Beverages"`
- `description_en` (TEXT), `description_gu` (TEXT), `description_hi` (TEXT)
- `price_label` (TEXT NOT NULL) — e.g., `"₹15 / piece | ₹500 / 1 kg"`
- `selling_points_json` (TEXT) — JSON array of USPs
- `primary_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `is_active` (INTEGER DEFAULT 1)
- `created_at` (TEXT), `updated_at` (TEXT)

### `context_profiles`
- `id` (TEXT PK)
- `brand_id` (TEXT FK -> `brand_profiles.id`)
- `title` (TEXT NOT NULL) — e.g., `"Home Kitchen Setup"`, `"Chef Character"`
- `profile_type` (TEXT NOT NULL) — `character` | `scene` | `style`
- `continuity_notes` (TEXT NOT NULL) — persistent prompt instructions (attire, lighting, utensils, mood)
- `reference_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `created_at` (TEXT)

### `family_members`
- `id` (TEXT PK)
- `name` (TEXT NOT NULL) — e.g., `"Member 1"` .. `"Member 5"`
- `account_label` (TEXT) — optional label for external free AI account (e.g., `"Google Flow #1"`)
- `color_tag` (TEXT) — UI badge color
- `is_active` (INTEGER DEFAULT 1)

### `media_assets`
- `id` (TEXT PK)
- `asset_kind` (TEXT NOT NULL) — `original_photo` | `original_clip` | `original_audio` | `derived_preview` | `derived_export`
- `is_immutable` (INTEGER NOT NULL DEFAULT 1) — `1` for all originals/imported AI clips; `0` only for disposable previews/exports
- `relative_path` (TEXT NOT NULL UNIQUE) — relative to workspace root (e.g., `originals/photos/thepla_01.jpg`)
- `mime_type` (TEXT NOT NULL)
- `width` (INTEGER), `height` (INTEGER), `duration_ms` (INTEGER)
- `sha256` (TEXT NOT NULL) — integrity check to verify originals are never modified
- `created_at` (TEXT NOT NULL)

### `static_creatives`
- `id` (TEXT PK)
- `template_id` (TEXT NOT NULL) — e.g., `product_poster`, `festival_wish`, `highlight_cover`, `review_card`
- `aspect_ratio` (TEXT NOT NULL) — `1:1` | `4:5` | `9:16`
- `product_id` (TEXT FK -> `product_items.id`, nullable)
- `source_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `slot_values_json` (TEXT NOT NULL) — multilingual headline, subheadline, price, CTA, language code
- `review_status` (TEXT NOT NULL DEFAULT 'pending_review') — `pending_review` | `approved` | `rejected`
- `export_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `created_at` (TEXT), `updated_at` (TEXT)

### `reel_projects`
- `id` (TEXT PK)
- `title` (TEXT NOT NULL)
- `formula_preset` (TEXT NOT NULL) — `three_clip_montage` | `one_clip_meme` | `real_photo_vfx` | `custom`
- `idea_script` (TEXT)
- `assigned_member_id` (TEXT FK -> `family_members.id`, nullable)
- `overlay_config_json` (TEXT) — title text, meme hook, language, font style, watermark enabled
- `audio_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `status` (TEXT NOT NULL DEFAULT 'draft') — `draft` | `in_progress` | `ready_to_assemble` | `exported`
- `export_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `created_at` (TEXT), `updated_at` (TEXT)

### `reel_shots`
- `id` (TEXT PK)
- `reel_id` (TEXT FK -> `reel_projects.id` ON DELETE CASCADE)
- `shot_order` (INTEGER NOT NULL)
- `target_duration_sec` (INTEGER NOT NULL DEFAULT 5)
- `product_id` (TEXT FK -> `product_items.id`, nullable)
- `context_profile_id` (TEXT FK -> `context_profiles.id`, nullable)
- `action_gesture_notes` (TEXT NOT NULL) — detailed gesture, movement, camera, lighting
- `compiled_prompt` (TEXT NOT NULL) — ready-to-copy prompt with injected Bible context
- `reference_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `clip_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `review_status` (TEXT NOT NULL DEFAULT 'planned') — `planned` | `waiting_credit` | `pending_review` | `approved` | `rejected`
- `rejection_notes` (TEXT)
- `updated_at` (TEXT)

### `calendar_entries`
- `id` (TEXT PK)
- `scheduled_date` (TEXT NOT NULL) — ISO `YYYY-MM-DD`
- `content_format` (TEXT NOT NULL) — `static_poster` | `festival_creative` | `meme_review` | `reel`
- `festival_tag` (TEXT) — e.g., `"Uttarayan"`, `"Diwali"`, `"Nutan Varshabhinandan"`
- `language` (TEXT NOT NULL DEFAULT 'gu') — `gu` | `hi` | `en` | `mixed`
- `assigned_member_id` (TEXT FK -> `family_members.id`, nullable)
- `static_creative_id` (TEXT FK -> `static_creatives.id`, nullable)
- `reel_project_id` (TEXT FK -> `reel_projects.id`, nullable)
- `status` (TEXT NOT NULL DEFAULT 'planned') — `planned` | `needs_assets` | `pending_review` | `ready_to_post` | `published`
- `caption_text` (TEXT)
- `hashtags` (TEXT)

### `render_jobs`
- `id` (TEXT PK)
- `job_type` (TEXT NOT NULL) — `static_export` | `reel_assembly`
- `target_id` (TEXT NOT NULL)
- `status` (TEXT NOT NULL) — `queued` | `running` | `completed` | `failed` | `cancelled`
- `progress_pct` (INTEGER NOT NULL DEFAULT 0)
- `error_message` (TEXT)
- `output_asset_id` (TEXT FK -> `media_assets.id`, nullable)
- `created_at` (TEXT), `updated_at` (TEXT)

## 3. State Transition Rules

- **Approval Gate**: A `CalendarEntry` CANNOT transition to `ready_to_post` if its linked `StaticCreative.review_status != 'approved'` or if its linked `ReelProject` has any `ReelShot` with `review_status != 'approved'`.
- **Immutability**: Any `MediaAsset` with `is_immutable = 1` CANNOT be overwritten or deleted via API; replacements create a new `MediaAsset` row and update the foreign key pointer.
