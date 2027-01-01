"""API routes for Shot-by-Shot Reel Planner & Assembly trigger (US4 & US5)."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query

from api.schemas_reels import (
    ReelProjectCreate,
    ReelProjectUpdate,
    ReelShotCreate,
    ReelShotUpdate,
    ShotReviewRequest,
)
from core.deps import get_db, get_settings
from services import media_service, prompt_service, reel_assembler
from services.reel_assembler import AssemblyPreconditionError

router = APIRouter(prefix="/api/reels", tags=["reels"])

PRESET_SHOT_TEMPLATES: dict[str, list[str]] = {
    "three_clip_montage": [
        "Wide establishing shot (warm lighting, slow push-in)",
        "Dynamic mid/action shot (pouring, plating, or steam rising)",
        "Hero close-up climax shot with space at top/bottom for title & logo",
    ],
    "one_clip_meme": [
        "5-second looping food/kitchen reaction or cheese-pull shot "
        "with clean upper space for meme text",
    ],
    "real_photo_vfx": [
        "Start from real product/storefront photo; animate subtle festive lights, "
        "steam, or gentle camera zoom while keeping food intact",
    ],
    "custom": [],
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _get_reel_with_shots(conn, reel_id: str) -> dict[str, object]:
    row = conn.execute("SELECT * FROM reel_projects WHERE id = ?", (reel_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"ReelProject not found: {reel_id}")
    reel = dict(row)
    reel["overlay_config"] = json.loads(reel.pop("overlay_config_json") or "{}")
    shots = conn.execute(
        "SELECT * FROM reel_shots WHERE reel_id = ? ORDER BY shot_order ASC",
        (reel_id,),
    ).fetchall()
    reel["shots"] = [dict(s) for s in shots]
    return reel


@router.get("")
def list_reels(member_id: str | None = Query(None), conn=Depends(get_db)):
    query = "SELECT * FROM reel_projects WHERE 1=1"
    params: list[object] = []
    if member_id:
        query += " AND assigned_member_id = ?"
        params.append(member_id)
    query += " ORDER BY updated_at DESC"
    rows = conn.execute(query, params).fetchall()
    return [_get_reel_with_shots(conn, str(r["id"])) for r in rows]


@router.post("", status_code=201)
def create_reel(payload: ReelProjectCreate, conn=Depends(get_db)):
    reel_id = f"reel-{uuid.uuid4().hex[:10]}"
    now = _utc_now()
    with conn:
        conn.execute(
            """
            INSERT INTO reel_projects (
                id, title, formula_preset, idea_script, assigned_member_id,
                overlay_config_json, audio_asset_id, status, export_asset_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, NULL, 'draft', NULL, ?, ?)
            """,
            (
                reel_id,
                payload.title,
                payload.formula_preset,
                payload.idea_script,
                payload.assigned_member_id,
                json.dumps(payload.overlay_config, ensure_ascii=False),
                now,
                now,
            ),
        )
        for idx, notes in enumerate(PRESET_SHOT_TEMPLATES.get(payload.formula_preset, []), start=1):
            shot_id = f"shot-{uuid.uuid4().hex[:10]}"
            compiled = prompt_service.compile_shot_prompt(
                conn, target_duration_sec=5, action_gesture_notes=notes
            )
            conn.execute(
                """
                INSERT INTO reel_shots (
                    id, reel_id, shot_order, target_duration_sec, product_id,
                    context_profile_id, action_gesture_notes, compiled_prompt,
                    reference_asset_id, clip_asset_id, review_status, rejection_notes, updated_at
                ) VALUES (?, ?, ?, 5, NULL, NULL, ?, ?, NULL, NULL, 'planned', '', ?)
                """,
                (shot_id, reel_id, idx, notes, compiled, now),
            )
    return _get_reel_with_shots(conn, reel_id)


@router.get("/{reel_id}")
def get_reel(reel_id: str, conn=Depends(get_db)):
    return _get_reel_with_shots(conn, reel_id)


@router.patch("/{reel_id}")
def update_reel(reel_id: str, payload: ReelProjectUpdate, conn=Depends(get_db)):
    current = _get_reel_with_shots(conn, reel_id)
    now = _utc_now()
    with conn:
        conn.execute(
            """
            UPDATE reel_projects
            SET title = ?, idea_script = ?, assigned_member_id = ?,
                overlay_config_json = ?, audio_asset_id = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                payload.title if payload.title is not None else current["title"],
                payload.idea_script if payload.idea_script is not None else current["idea_script"],
                payload.assigned_member_id
                if payload.assigned_member_id is not None
                else current["assigned_member_id"],
                json.dumps(
                    payload.overlay_config
                    if payload.overlay_config is not None
                    else current["overlay_config"],
                    ensure_ascii=False,
                ),
                payload.audio_asset_id
                if payload.audio_asset_id is not None
                else current["audio_asset_id"],
                now,
                reel_id,
            ),
        )
    return _get_reel_with_shots(conn, reel_id)


@router.post("/{reel_id}/shots", status_code=201)
def add_shot(
    reel_id: str,
    payload: ReelShotCreate,
    conn=Depends(get_db),
    settings=Depends(get_settings),
):
    _get_reel_with_shots(conn, reel_id)
    ref_path: Path | None = None
    if payload.reference_asset_id:
        _, ref_path = media_service.resolve_media_file(conn, settings, payload.reference_asset_id)

    compiled = prompt_service.compile_shot_prompt(
        conn,
        target_duration_sec=payload.target_duration_sec,
        action_gesture_notes=payload.action_gesture_notes,
        product_id=payload.product_id,
        context_profile_id=payload.context_profile_id,
        reference_image_path=ref_path,
    )
    shot_id = f"shot-{uuid.uuid4().hex[:10]}"
    now = _utc_now()
    with conn:
        conn.execute(
            """
            INSERT INTO reel_shots (
                id, reel_id, shot_order, target_duration_sec, product_id,
                context_profile_id, action_gesture_notes, compiled_prompt,
                reference_asset_id, clip_asset_id, review_status, rejection_notes, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, 'planned', '', ?)
            """,
            (
                shot_id,
                reel_id,
                payload.shot_order,
                payload.target_duration_sec,
                payload.product_id,
                payload.context_profile_id,
                payload.action_gesture_notes,
                compiled,
                payload.reference_asset_id,
                now,
            ),
        )
    row = conn.execute("SELECT * FROM reel_shots WHERE id = ?", (shot_id,)).fetchone()
    return dict(row)


@router.patch("/{reel_id}/shots/{shot_id}")
def update_shot(
    reel_id: str,
    shot_id: str,
    payload: ReelShotUpdate,
    conn=Depends(get_db),
    settings=Depends(get_settings),
):
    row = conn.execute(
        "SELECT * FROM reel_shots WHERE id = ? AND reel_id = ?", (shot_id, reel_id)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="ReelShot not found")
    current = dict(row)

    new_notes = (
        payload.action_gesture_notes
        if payload.action_gesture_notes is not None
        else current["action_gesture_notes"]
    )
    new_ref = (
        payload.reference_asset_id
        if payload.reference_asset_id is not None
        else current["reference_asset_id"]
    )
    new_clip = (
        payload.clip_asset_id if payload.clip_asset_id is not None else current["clip_asset_id"]
    )

    # Importing a clip automatically enters pending_review (Principle IV: Human-in-the-loop)
    if payload.clip_asset_id is not None:
        new_status = "pending_review"
    elif payload.review_status is not None:
        new_status = payload.review_status
    else:
        new_status = current["review_status"]

    ref_path: Path | None = None
    if new_ref:
        _, ref_path = media_service.resolve_media_file(conn, settings, str(new_ref))

    compiled = prompt_service.compile_shot_prompt(
        conn,
        target_duration_sec=int(current["target_duration_sec"]),
        action_gesture_notes=str(new_notes),
        product_id=current["product_id"],
        context_profile_id=current["context_profile_id"],
        reference_image_path=ref_path,
    )
    now = _utc_now()
    with conn:
        conn.execute(
            """
            UPDATE reel_shots
            SET action_gesture_notes = ?, compiled_prompt = ?, reference_asset_id = ?,
                clip_asset_id = ?, review_status = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_notes, compiled, new_ref, new_clip, new_status, now, shot_id),
        )
    updated = conn.execute("SELECT * FROM reel_shots WHERE id = ?", (shot_id,)).fetchone()
    return dict(updated)


@router.post("/{reel_id}/shots/{shot_id}/review")
def review_shot(reel_id: str, shot_id: str, payload: ShotReviewRequest, conn=Depends(get_db)):
    row = conn.execute(
        "SELECT * FROM reel_shots WHERE id = ? AND reel_id = ?", (shot_id, reel_id)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="ReelShot not found")
    now = _utc_now()
    with conn:
        conn.execute(
            """
            UPDATE reel_shots
            SET review_status = ?, rejection_notes = ?, updated_at = ?
            WHERE id = ?
            """,
            (payload.decision, payload.notes, now, shot_id),
        )
    updated = conn.execute("SELECT * FROM reel_shots WHERE id = ?", (shot_id,)).fetchone()
    return dict(updated)


@router.post("/{reel_id}/assemble", status_code=202)
def assemble_reel(
    reel_id: str, conn=Depends(get_db), settings=Depends(get_settings)
):
    try:
        return reel_assembler.enqueue_reel_assembly(conn, settings, reel_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AssemblyPreconditionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
