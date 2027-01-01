"""Service layer for 365-Day Content Calendar, Today's Queue, and approval gates."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import date, timedelta

from api.schemas_calendar import CalendarEntryCreate, CalendarEntryUpdate


class ApprovalGateError(ValueError):
    """Raised when attempting to mark an entry ready_to_post with unapproved assets."""


FIXED_FESTIVALS: dict[str, str] = {
    "01-01": "New Year",
    "01-14": "Uttarayan / Makar Sankranti",
    "01-26": "Republic Day",
    "08-15": "Independence Day",
    "12-25": "Christmas",
}

ALTERNATING_FORMATS = [
    ("static_poster", "gu"),
    ("meme_review", "hi"),
    ("static_poster", "en"),
    ("reel", "mixed"),
]

MEMBER_IDS = ["member-1", "member-2", "member-3", "member-4", "member-5"]


def _check_approval_gate(conn: sqlite3.Connection, entry: dict[str, object]) -> None:
    static_id = entry.get("static_creative_id")
    reel_id = entry.get("reel_project_id")

    if static_id:
        row = conn.execute(
            "SELECT review_status FROM static_creatives WHERE id = ?", (static_id,)
        ).fetchone()
        if row is None or row["review_status"] != "approved":
            raise ApprovalGateError(
                "Cannot mark ready_to_post: linked StaticCreative is not approved."
            )

    if reel_id:
        shots = conn.execute(
            "SELECT review_status FROM reel_shots WHERE reel_id = ?", (reel_id,)
        ).fetchall()
        if not shots or any(s["review_status"] != "approved" for s in shots):
            raise ApprovalGateError(
                "Cannot mark ready_to_post: all shots in linked ReelProject must be approved."
            )


def list_calendar(
    conn: sqlite3.Connection, *, start_date: str, end_date: str, member_id: str | None = None
) -> list[dict[str, object]]:
    query = "SELECT * FROM calendar_entries WHERE scheduled_date BETWEEN ? AND ?"
    params: list[object] = [start_date, end_date]
    if member_id:
        query += " AND assigned_member_id = ?"
        params.append(member_id)
    query += " ORDER BY scheduled_date ASC"
    rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def get_entry(conn: sqlite3.Connection, entry_id: str) -> dict[str, object]:
    row = conn.execute("SELECT * FROM calendar_entries WHERE id = ?", (entry_id,)).fetchone()
    if row is None:
        raise KeyError(f"CalendarEntry not found: {entry_id}")
    return dict(row)


def create_entry(conn: sqlite3.Connection, payload: CalendarEntryCreate) -> dict[str, object]:
    entry_id = f"cal-{uuid.uuid4().hex[:10]}"
    with conn:
        conn.execute(
            """
            INSERT INTO calendar_entries (
                id, scheduled_date, content_format, festival_tag, language,
                assigned_member_id, static_creative_id, reel_project_id,
                status, caption_text, hashtags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'planned', ?, ?)
            """,
            (
                entry_id,
                payload.scheduled_date,
                payload.content_format,
                payload.festival_tag,
                payload.language,
                payload.assigned_member_id,
                payload.static_creative_id,
                payload.reel_project_id,
                payload.caption_text,
                payload.hashtags,
            ),
        )
    return get_entry(conn, entry_id)


def update_entry(
    conn: sqlite3.Connection, entry_id: str, payload: CalendarEntryUpdate
) -> dict[str, object]:
    current = get_entry(conn, entry_id)
    merged = {
        "content_format": payload.content_format or current["content_format"],
        "festival_tag": (
            payload.festival_tag if payload.festival_tag is not None else current["festival_tag"]
        ),
        "language": payload.language or current["language"],
        "assigned_member_id": (
            payload.assigned_member_id
            if payload.assigned_member_id is not None
            else current["assigned_member_id"]
        ),
        "static_creative_id": (
            payload.static_creative_id
            if payload.static_creative_id is not None
            else current["static_creative_id"]
        ),
        "reel_project_id": (
            payload.reel_project_id
            if payload.reel_project_id is not None
            else current["reel_project_id"]
        ),
        "status": payload.status or current["status"],
        "caption_text": (
            payload.caption_text if payload.caption_text is not None else current["caption_text"]
        ),
        "hashtags": payload.hashtags if payload.hashtags is not None else current["hashtags"],
    }
    if merged["status"] in {"ready_to_post", "published"}:
        _check_approval_gate(conn, merged)

    with conn:
        conn.execute(
            """
            UPDATE calendar_entries
            SET content_format = ?, festival_tag = ?, language = ?, assigned_member_id = ?,
                static_creative_id = ?, reel_project_id = ?, status = ?,
                caption_text = ?, hashtags = ?
            WHERE id = ?
            """,
            (
                merged["content_format"],
                merged["festival_tag"],
                merged["language"],
                merged["assigned_member_id"],
                merged["static_creative_id"],
                merged["reel_project_id"],
                merged["status"],
                merged["caption_text"],
                merged["hashtags"],
                entry_id,
            ),
        )
    return get_entry(conn, entry_id)


def seed_year(conn: sqlite3.Connection, *, start_date_str: str, days: int = 365) -> int:
    """Populate alternating daily slots without overwriting existing dates."""
    start = date.fromisoformat(start_date_str)
    existing_dates = {
        row["scheduled_date"]
        for row in conn.execute("SELECT scheduled_date FROM calendar_entries").fetchall()
    }
    inserted = 0
    with conn:
        for offset in range(days):
            d = start + timedelta(days=offset)
            iso = d.isoformat()
            if iso in existing_dates:
                continue
            mm_dd = iso[5:]
            festival = FIXED_FESTIVALS.get(mm_dd, "")
            if festival:
                fmt, lang = "festival_creative", "gu"
            else:
                fmt, lang = ALTERNATING_FORMATS[offset % len(ALTERNATING_FORMATS)]
            member_id = MEMBER_IDS[offset % len(MEMBER_IDS)]
            entry_id = f"cal-{iso}"
            conn.execute(
                """
                INSERT INTO calendar_entries (
                    id, scheduled_date, content_format, festival_tag, language,
                    assigned_member_id, status, caption_text, hashtags
                ) VALUES (
                    ?, ?, ?, ?, ?, ?, 'planned', '', '#ThakarRasoi #HomemadeFood #AhmedabadFood'
                )
                """,
                (entry_id, iso, fmt, festival, lang, member_id),
            )
            inserted += 1
    return inserted


def get_todays_queue(
    conn: sqlite3.Connection, *, today_str: str, member_id: str | None = None
) -> dict[str, object]:
    """Return today's entries, upcoming 7-day gap dates, and active shots for member."""
    today_entries = list_calendar(
        conn, start_date=today_str, end_date=today_str, member_id=member_id
    )
    today_d = date.fromisoformat(today_str)
    end_7 = (today_d + timedelta(days=6)).isoformat()
    upcoming = list_calendar(conn, start_date=today_str, end_date=end_7, member_id=None)
    scheduled_dates = {e["scheduled_date"] for e in upcoming}
    gap_dates = [
        (today_d + timedelta(days=i)).isoformat()
        for i in range(7)
        if (today_d + timedelta(days=i)).isoformat() not in scheduled_dates
    ]

    shot_query = """
        SELECT rs.*, rp.title AS reel_title, rp.assigned_member_id
        FROM reel_shots rs
        JOIN reel_projects rp ON rp.id = rs.reel_id
        WHERE rs.review_status != 'approved'
    """
    shot_params: list[object] = []
    if member_id:
        shot_query += " AND rp.assigned_member_id = ?"
        shot_params.append(member_id)
    shot_query += " ORDER BY rs.updated_at DESC LIMIT 20"
    pending_shots = [dict(r) for r in conn.execute(shot_query, shot_params).fetchall()]

    return {
        "date": today_str,
        "today_entries": today_entries,
        "upcoming_7_days": upcoming,
        "gap_dates": gap_dates,
        "pending_shots": pending_shots,
    }
