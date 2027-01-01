"""Pydantic schemas for Shot-by-Shot Reel Planner & Assembler (US4 & US5)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

FormulaPreset = Literal["three_clip_montage", "one_clip_meme", "real_photo_vfx", "custom"]
ShotReviewStatus = Literal["planned", "waiting_credit", "pending_review", "approved", "rejected"]


class ReelProjectCreate(BaseModel):
    title: str = Field(min_length=1)
    formula_preset: FormulaPreset = "three_clip_montage"
    idea_script: str = ""
    assigned_member_id: str | None = None
    overlay_config: dict[str, object] = Field(default_factory=dict)


class ReelProjectUpdate(BaseModel):
    title: str | None = None
    idea_script: str | None = None
    assigned_member_id: str | None = None
    overlay_config: dict[str, object] | None = None
    audio_asset_id: str | None = None


class ReelShotCreate(BaseModel):
    shot_order: int = Field(ge=1)
    target_duration_sec: int = Field(default=5, ge=2, le=15)
    product_id: str | None = None
    context_profile_id: str | None = None
    action_gesture_notes: str = Field(min_length=1)
    reference_asset_id: str | None = None


class ReelShotUpdate(BaseModel):
    action_gesture_notes: str | None = None
    reference_asset_id: str | None = None
    clip_asset_id: str | None = None
    review_status: Literal["planned", "waiting_credit"] | None = None


class ShotReviewRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    notes: str = ""
