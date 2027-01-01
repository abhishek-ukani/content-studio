"""Pydantic schemas for Product & Context Bible (US1)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class BrandProfileUpdate(BaseModel):
    name: str | None = None
    handle: str | None = None
    tagline: str | None = None
    phone_cta: str | None = None
    location: str | None = None
    delivery_zones: list[str] | None = None
    colors: dict[str, str] | None = None
    logo_asset_id: str | None = None


class ProductItemCreate(BaseModel):
    name: str = Field(min_length=1)
    category: str = Field(min_length=1)
    description_en: str = ""
    description_gu: str = ""
    description_hi: str = ""
    price_label: str = Field(min_length=1)
    selling_points: list[str] = Field(default_factory=list)
    primary_asset_id: str | None = None


class ProductItemUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    description_en: str | None = None
    description_gu: str | None = None
    description_hi: str | None = None
    price_label: str | None = None
    selling_points: list[str] | None = None
    primary_asset_id: str | None = None
    is_active: bool | None = None


class ContextProfileCreate(BaseModel):
    title: str = Field(min_length=1)
    profile_type: Literal["character", "scene", "style"]
    continuity_notes: str = Field(min_length=1)
    reference_asset_id: str | None = None


class FamilyMemberCreate(BaseModel):
    name: str = Field(min_length=1)
    account_label: str = ""
    color_tag: str = "#1E4D2B"
