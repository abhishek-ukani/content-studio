"""API routes for Static Creative Studio (US3)."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from core.deps import get_db, get_settings
from services import bible_service, media_service, prompt_service
from services.template_renderer import overlay_logo_on_image, render_static_creative
from services.templates.definitions import TEMPLATES

router = APIRouter(prefix="/api/creatives", tags=["creatives"])


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class StaticCreativeCreate(BaseModel):
    template_id: str = Field(min_length=1)
    aspect_ratio: Literal["1:1", "4:5", "9:16"] = "4:5"
    product_id: str | None = None
    source_asset_id: str | None = None
    slot_values: dict[str, str] = Field(default_factory=dict)


class ReviewNote(BaseModel):
    notes: str = ""


class StaticPromptCompileRequest(BaseModel):
    template_id: str = Field(min_length=1)
    aspect_ratio: Literal["1:1", "4:5", "9:16"] = "4:5"
    language: Literal["gu", "hi", "en"] = "gu"
    creative_direction: str = ""
    headline: str = ""
    subheadline: str = ""
    price_label: str = ""
    cta_text: str = ""
    product_id: str | None = None
    context_profile_id: str | None = None
    reference_asset_id: str | None = None


class AttachGeneratedRequest(BaseModel):
    asset_id: str = Field(min_length=1)
    overlay_logo: bool = False
    logo_position: Literal["top_left", "top_center", "top_right", "bottom_right"] = "top_left"


def _format_creative(row) -> dict[str, object]:
    d = dict(row)
    d["slot_values"] = json.loads(d.pop("slot_values_json"))
    return d


@router.get("/templates")
def list_templates():
    return [
        {
            "id": t.id,
            "name": t.name,
            "description": t.description,
            "default_aspect": t.default_aspect,
            "slots": list(t.slots),
        }
        for t in TEMPLATES.values()
    ]


@router.get("")
def list_creatives(conn=Depends(get_db)):
    rows = conn.execute("SELECT * FROM static_creatives ORDER BY created_at DESC").fetchall()
    return [_format_creative(r) for r in rows]


@router.post("", status_code=201)
def create_creative(payload: StaticCreativeCreate, conn=Depends(get_db)):
    if payload.template_id not in TEMPLATES:
        raise HTTPException(status_code=400, detail=f"Unknown template: {payload.template_id}")
    creative_id = f"sc-{uuid.uuid4().hex[:10]}"
    now = _utc_now()
    with conn:
        conn.execute(
            """
            INSERT INTO static_creatives (
                id, template_id, aspect_ratio, product_id, source_asset_id,
                slot_values_json, review_status, export_asset_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'pending_review', NULL, ?, ?)
            """,
            (
                creative_id,
                payload.template_id,
                payload.aspect_ratio,
                payload.product_id,
                payload.source_asset_id,
                json.dumps(payload.slot_values, ensure_ascii=False),
                now,
                now,
            ),
        )
    row = conn.execute("SELECT * FROM static_creatives WHERE id = ?", (creative_id,)).fetchone()
    return _format_creative(row)


def _render_creative_output(
    conn, settings, creative_id: str, *, is_export: bool
) -> dict[str, object]:
    row = conn.execute("SELECT * FROM static_creatives WHERE id = ?", (creative_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"StaticCreative not found: {creative_id}")
    creative = _format_creative(row)

    brand = bible_service.get_brand(conn)
    source_path: Path | None = None
    if creative["source_asset_id"]:
        _, source_path = media_service.resolve_media_file(
            conn, settings, str(creative["source_asset_id"])
        )

    filename = f"{creative_id}_{'export' if is_export else 'preview'}_{uuid.uuid4().hex[:6]}.png"
    rel_dir = "exports/images" if is_export else "derived/previews"
    rel_path = f"{rel_dir}/{filename}"
    out_path = settings.workspace_root / rel_path

    w, h, warnings = render_static_creative(
        settings,
        template_id=str(creative["template_id"]),
        aspect_ratio=str(creative["aspect_ratio"]),
        slot_values=dict(creative["slot_values"]),  # type: ignore[arg-type]
        brand_colors=dict(brand["colors"]),  # type: ignore[arg-type]
        brand_name=str(brand["name"]),
        phone_cta=str(brand["phone_cta"]),
        source_image_path=source_path,
        output_path=out_path,
    )

    asset = media_service.register_derived_media(
        conn,
        settings,
        asset_kind="derived_export" if is_export else "derived_preview",
        relative_path=rel_path,
        mime_type="image/png",
        width=w,
        height=h,
    )
    if is_export:
        with conn:
            conn.execute(
                "UPDATE static_creatives SET export_asset_id = ?, updated_at = ? WHERE id = ?",
                (asset["id"], _utc_now(), creative_id),
            )
    return {"asset": asset, "warnings": warnings}


@router.post("/{creative_id}/preview")
def preview_creative(
    creative_id: str, conn=Depends(get_db), settings=Depends(get_settings)
):
    return _render_creative_output(conn, settings, creative_id, is_export=False)


@router.post("/{creative_id}/approve")
def approve_creative(creative_id: str, conn=Depends(get_db)):
    cur = conn.execute(
        "UPDATE static_creatives SET review_status = 'approved', updated_at = ? WHERE id = ?",
        (_utc_now(), creative_id),
    )
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="StaticCreative not found")
    conn.commit()
    return {"id": creative_id, "review_status": "approved"}


@router.post("/{creative_id}/reject")
def reject_creative(creative_id: str, _: ReviewNote, conn=Depends(get_db)):
    cur = conn.execute(
        "UPDATE static_creatives SET review_status = 'rejected', updated_at = ? WHERE id = ?",
        (_utc_now(), creative_id),
    )
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="StaticCreative not found")
    conn.commit()
    return {"id": creative_id, "review_status": "rejected"}


@router.post("/{creative_id}/export")
def export_creative(
    creative_id: str, conn=Depends(get_db), settings=Depends(get_settings)
):
    return _render_creative_output(conn, settings, creative_id, is_export=True)


@router.get("/project-guide")
def project_guide(conn=Depends(get_db)):
    return {"guide": prompt_service.compile_brand_project_guide(conn)}


@router.post("/{creative_id}/attach-generated")
def attach_generated_banner(
    creative_id: str,
    payload: AttachGeneratedRequest,
    conn=Depends(get_db),
    settings=Depends(get_settings),
):
    row = conn.execute("SELECT id FROM static_creatives WHERE id = ?", (creative_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="StaticCreative not found")
    asset, base_path = media_service.resolve_media_file(conn, settings, payload.asset_id)

    final_asset = asset
    if payload.overlay_logo:
        brand = bible_service.get_brand(conn)
        logo_id = brand.get("logo_asset_id")
        if logo_id:
            _, logo_path = media_service.resolve_media_file(conn, settings, str(logo_id))
            rel_path = f"exports/images/{creative_id}_logo_{uuid.uuid4().hex[:6]}.png"
            out_path = settings.workspace_root / rel_path
            w, h = overlay_logo_on_image(
                base_image_path=base_path,
                logo_image_path=logo_path,
                output_path=out_path,
                position=payload.logo_position,
            )
            final_asset = media_service.register_derived_media(
                conn,
                settings,
                asset_kind="derived_export",
                relative_path=rel_path,
                mime_type="image/png",
                width=w,
                height=h,
            )

    with conn:
        conn.execute(
            "UPDATE static_creatives SET export_asset_id = ?, updated_at = ? WHERE id = ?",
            (final_asset["id"], _utc_now(), creative_id),
        )
    updated = conn.execute("SELECT * FROM static_creatives WHERE id = ?", (creative_id,)).fetchone()
    return {"creative": _format_creative(updated), "asset": final_asset}
