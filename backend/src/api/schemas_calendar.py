"""Pydantic schemas for 365-Day Content Calendar & Today's Queue (US2)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

ContentFormat = Literal["static_poster", "festival_creative", "meme_review", "reel"]
LanguageCode = Literal["gu", "hi", "en", "mixed"]
CalendarStatus = Literal["planned", "needs_assets", "pending_review", "ready_to_post", "published"]


class CalendarEntryCreate(BaseModel):
    scheduled_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    content_format: ContentFormat
    festival_tag: str = ""
    language: LanguageCode = "gu"
    assigned_member_id: str | None = None
    static_creative_id: str | None = None
    reel_project_id: str | None = None
    caption_text: str = ""
    hashtags: str = ""


class CalendarEntryUpdate(BaseModel):
    content_format: ContentFormat | None = None
    festival_tag: str | None = None
    language: LanguageCode | None = None
    assigned_member_id: str | None = None
    static_creative_id: str | None = None
    reel_project_id: str | None = None
    status: CalendarStatus | None = None
    caption_text: str | None = None
    hashtags: str | None = None


class SeedYearRequest(BaseModel):
    start_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    days: int = Field(default=365, ge=1, le=366)
