"""API routes for RenderJob status polling and cancellation (US5)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from core.deps import get_db
from services import reel_assembler

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/{job_id}")
def get_job(job_id: str, conn=Depends(get_db)):
    row = conn.execute("SELECT * FROM render_jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"RenderJob not found: {job_id}")
    return dict(row)


@router.post("/{job_id}/cancel")
def cancel_job(job_id: str, conn=Depends(get_db)):
    try:
        return reel_assembler.cancel_job(conn, job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
