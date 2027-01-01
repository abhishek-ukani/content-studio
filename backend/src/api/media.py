"""Immutable media upload, streaming, and safe derived-file deletion routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from core.deps import get_db, get_settings
from services.media_service import (
    ImmutableMediaError,
    MediaValidationError,
    delete_derived_media,
    resolve_media_file,
    save_uploaded_media,
)

router = APIRouter(prefix="/api/media", tags=["media"])


@router.post("/upload")
async def upload_media(
    file: UploadFile = File(...),
    asset_kind: str = Form(...),
    conn=Depends(get_db),
    settings=Depends(get_settings),
):
    data = await file.read()
    try:
        return save_uploaded_media(
            conn,
            settings,
            filename=file.filename or "upload.bin",
            mime_type=file.content_type or "application/octet-stream",
            asset_kind=asset_kind,
            data=data,
        )
    except MediaValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{asset_id}/file")
def stream_media_file(
    asset_id: str,
    conn=Depends(get_db),
    settings=Depends(get_settings),
):
    try:
        asset, abs_path = resolve_media_file(conn, settings, asset_id)
    except (KeyError, FileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FileResponse(path=abs_path, media_type=str(asset["mime_type"]))


@router.delete("/{asset_id}")
def remove_derived_media(
    asset_id: str,
    confirm: bool = Query(False),
    conn=Depends(get_db),
    settings=Depends(get_settings),
):
    if not confirm:
        raise HTTPException(
            status_code=400,
            detail="Explicit confirmation (confirm=true) is required to delete derived media.",
        )
    try:
        delete_derived_media(conn, settings, asset_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ImmutableMediaError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return {"deleted": asset_id}
