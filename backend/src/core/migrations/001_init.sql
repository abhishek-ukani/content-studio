-- 001_init.sql: Core schema for FoodIQ Content Studio MVP

CREATE TABLE IF NOT EXISTS media_assets (
    id TEXT PRIMARY KEY,
    asset_kind TEXT NOT NULL CHECK (
        asset_kind IN (
            'original_photo',
            'original_clip',
            'original_audio',
            'derived_preview',
            'derived_export'
        )
    ),
    is_immutable INTEGER NOT NULL DEFAULT 1 CHECK (is_immutable IN (0, 1)),
    relative_path TEXT NOT NULL UNIQUE,
    mime_type TEXT NOT NULL,
    width INTEGER,
    height INTEGER,
    duration_ms INTEGER,
    sha256 TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS brand_profiles (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    handle TEXT NOT NULL DEFAULT '',
    tagline TEXT NOT NULL DEFAULT '',
    phone_cta TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    delivery_zones_json TEXT NOT NULL DEFAULT '[]',
    colors_json TEXT NOT NULL DEFAULT '{}',
    logo_asset_id TEXT REFERENCES media_assets(id),
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS product_items (
    id TEXT PRIMARY KEY,
    brand_id TEXT NOT NULL REFERENCES brand_profiles(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    description_en TEXT NOT NULL DEFAULT '',
    description_gu TEXT NOT NULL DEFAULT '',
    description_hi TEXT NOT NULL DEFAULT '',
    price_label TEXT NOT NULL,
    selling_points_json TEXT NOT NULL DEFAULT '[]',
    primary_asset_id TEXT REFERENCES media_assets(id),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS context_profiles (
    id TEXT PRIMARY KEY,
    brand_id TEXT NOT NULL REFERENCES brand_profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    profile_type TEXT NOT NULL CHECK (profile_type IN ('character', 'scene', 'style')),
    continuity_notes TEXT NOT NULL,
    reference_asset_id TEXT REFERENCES media_assets(id),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS family_members (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    account_label TEXT NOT NULL DEFAULT '',
    color_tag TEXT NOT NULL DEFAULT '#1E4D2B',
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS static_creatives (
    id TEXT PRIMARY KEY,
    template_id TEXT NOT NULL,
    aspect_ratio TEXT NOT NULL CHECK (aspect_ratio IN ('1:1', '4:5', '9:16')),
    product_id TEXT REFERENCES product_items(id),
    source_asset_id TEXT REFERENCES media_assets(id),
    slot_values_json TEXT NOT NULL DEFAULT '{}',
    review_status TEXT NOT NULL DEFAULT 'pending_review' CHECK (
        review_status IN ('pending_review', 'approved', 'rejected')
    ),
    export_asset_id TEXT REFERENCES media_assets(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reel_projects (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    formula_preset TEXT NOT NULL CHECK (
        formula_preset IN ('three_clip_montage', 'one_clip_meme', 'real_photo_vfx', 'custom')
    ),
    idea_script TEXT NOT NULL DEFAULT '',
    assigned_member_id TEXT REFERENCES family_members(id),
    overlay_config_json TEXT NOT NULL DEFAULT '{}',
    audio_asset_id TEXT REFERENCES media_assets(id),
    status TEXT NOT NULL DEFAULT 'draft' CHECK (
        status IN ('draft', 'in_progress', 'ready_to_assemble', 'exported')
    ),
    export_asset_id TEXT REFERENCES media_assets(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reel_shots (
    id TEXT PRIMARY KEY,
    reel_id TEXT NOT NULL REFERENCES reel_projects(id) ON DELETE CASCADE,
    shot_order INTEGER NOT NULL,
    target_duration_sec INTEGER NOT NULL DEFAULT 5,
    product_id TEXT REFERENCES product_items(id),
    context_profile_id TEXT REFERENCES context_profiles(id),
    action_gesture_notes TEXT NOT NULL,
    compiled_prompt TEXT NOT NULL,
    reference_asset_id TEXT REFERENCES media_assets(id),
    clip_asset_id TEXT REFERENCES media_assets(id),
    review_status TEXT NOT NULL DEFAULT 'planned' CHECK (
        review_status IN ('planned', 'waiting_credit', 'pending_review', 'approved', 'rejected')
    ),
    rejection_notes TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS calendar_entries (
    id TEXT PRIMARY KEY,
    scheduled_date TEXT NOT NULL,
    content_format TEXT NOT NULL CHECK (
        content_format IN ('static_poster', 'festival_creative', 'meme_review', 'reel')
    ),
    festival_tag TEXT NOT NULL DEFAULT '',
    language TEXT NOT NULL DEFAULT 'gu' CHECK (language IN ('gu', 'hi', 'en', 'mixed')),
    assigned_member_id TEXT REFERENCES family_members(id),
    static_creative_id TEXT REFERENCES static_creatives(id),
    reel_project_id TEXT REFERENCES reel_projects(id),
    status TEXT NOT NULL DEFAULT 'planned' CHECK (
        status IN ('planned', 'needs_assets', 'pending_review', 'ready_to_post', 'published')
    ),
    caption_text TEXT NOT NULL DEFAULT '',
    hashtags TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_calendar_date ON calendar_entries(scheduled_date);

CREATE TABLE IF NOT EXISTS render_jobs (
    id TEXT PRIMARY KEY,
    job_type TEXT NOT NULL CHECK (job_type IN ('static_export', 'reel_assembly')),
    target_id TEXT NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN ('queued', 'running', 'completed', 'failed', 'cancelled')
    ),
    progress_pct INTEGER NOT NULL DEFAULT 0,
    error_message TEXT NOT NULL DEFAULT '',
    output_asset_id TEXT REFERENCES media_assets(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
