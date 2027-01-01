"""API routes for 365-Day Content Calendar & Today's Queue (US2)."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from api.schemas_calendar import CalendarEntryCreate, CalendarEntryUpdate, SeedYearRequest
from core.deps import get_db
from services import calendar_service
from services.calendar_service import ApprovalGateError

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


@router.get("/today")
def get_today(
    today: str | None = Query(None),
    member_id: str | None = Query(None),
    conn=Depends(get_db),
):
    target_date = today or date.today().isoformat()
    return calendar_service.get_todays_queue(conn, today_str=target_date, member_id=member_id)


@router.get("")
def list_entries(
    start: str = Query(...),
    end: str = Query(...),
    member_id: str | None = Query(None),
    conn=Depends(get_db),
):
    return calendar_service.list_calendar(
        conn, start_date=start, end_date=end, member_id=member_id
    )


@router.post("/seed-year")
def seed_year(payload: SeedYearRequest, conn=Depends(get_db)):
    created = calendar_service.seed_year(
        conn, start_date_str=payload.start_date, days=payload.days
    )
    return {"created": created}


@router.post("", status_code=201)
def create_entry(payload: CalendarEntryCreate, conn=Depends(get_db)):
    return calendar_service.create_entry(conn, payload)


@router.patch("/{entry_id}")
def update_entry(entry_id: str, payload: CalendarEntryUpdate, conn=Depends(get_db)):
    try:
        return calendar_service.update_entry(conn, entry_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ApprovalGateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
