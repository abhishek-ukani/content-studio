"""Service layer for Product & Context Bible (Brand, Products, Context, Members)."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone

from api.schemas_bible import (
    BrandProfileUpdate,
    ContextProfileCreate,
    FamilyMemberCreate,
    ProductItemCreate,
    ProductItemUpdate,
)

DEFAULT_BRAND_ID = "brand-thakar-rasoi"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _format_brand(row: sqlite3.Row) -> dict[str, object]:
    d = dict(row)
    d["delivery_zones"] = json.loads(d.pop("delivery_zones_json"))
    d["colors"] = json.loads(d.pop("colors_json"))
    return d


def _format_product(row: sqlite3.Row) -> dict[str, object]:
    d = dict(row)
    d["selling_points"] = json.loads(d.pop("selling_points_json"))
    d["is_active"] = bool(d["is_active"])
    return d


def get_brand(conn: sqlite3.Connection, brand_id: str = DEFAULT_BRAND_ID) -> dict[str, object]:
    row = conn.execute("SELECT * FROM brand_profiles WHERE id = ?", (brand_id,)).fetchone()
    if row is None:
        raise KeyError(f"BrandProfile not found: {brand_id}")
    return _format_brand(row)


def update_brand(
    conn: sqlite3.Connection, payload: BrandProfileUpdate, brand_id: str = DEFAULT_BRAND_ID
) -> dict[str, object]:
    current = get_brand(conn, brand_id)
    now = _utc_now()
    with conn:
        conn.execute(
            """
            UPDATE brand_profiles
            SET name = ?, handle = ?, tagline = ?, phone_cta = ?, location = ?,
                delivery_zones_json = ?, colors_json = ?, logo_asset_id = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                payload.name if payload.name is not None else current["name"],
                payload.handle if payload.handle is not None else current["handle"],
                payload.tagline if payload.tagline is not None else current["tagline"],
                payload.phone_cta if payload.phone_cta is not None else current["phone_cta"],
                payload.location if payload.location is not None else current["location"],
                json.dumps(
                    payload.delivery_zones
                    if payload.delivery_zones is not None
                    else current["delivery_zones"]
                ),
                json.dumps(payload.colors if payload.colors is not None else current["colors"]),
                payload.logo_asset_id
                if payload.logo_asset_id is not None
                else current["logo_asset_id"],
                now,
                brand_id,
            ),
        )
    return get_brand(conn, brand_id)


def list_products(
    conn: sqlite3.Connection,
    *,
    category: str | None = None,
    active_only: bool = False,
) -> list[dict[str, object]]:
    query = "SELECT * FROM product_items WHERE 1=1"
    params: list[object] = []
    if category:
        query += " AND category = ?"
        params.append(category)
    if active_only:
        query += " AND is_active = 1"
    query += " ORDER BY created_at ASC, name ASC"
    rows = conn.execute(query, params).fetchall()
    return [_format_product(r) for r in rows]


def get_product(conn: sqlite3.Connection, product_id: str) -> dict[str, object]:
    row = conn.execute("SELECT * FROM product_items WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        raise KeyError(f"ProductItem not found: {product_id}")
    return _format_product(row)


def create_product(conn: sqlite3.Connection, payload: ProductItemCreate) -> dict[str, object]:
    product_id = f"prod-{uuid.uuid4().hex[:10]}"
    now = _utc_now()
    with conn:
        conn.execute(
            """
            INSERT INTO product_items (
                id, brand_id, name, category, description_en, description_gu,
                description_hi, price_label, selling_points_json, primary_asset_id,
                is_active, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (
                product_id,
                DEFAULT_BRAND_ID,
                payload.name,
                payload.category,
                payload.description_en,
                payload.description_gu,
                payload.description_hi,
                payload.price_label,
                json.dumps(payload.selling_points, ensure_ascii=False),
                payload.primary_asset_id,
                now,
                now,
            ),
        )
    return get_product(conn, product_id)


def update_product(
    conn: sqlite3.Connection, product_id: str, payload: ProductItemUpdate
) -> dict[str, object]:
    current = get_product(conn, product_id)
    now = _utc_now()
    with conn:
        conn.execute(
            """
            UPDATE product_items
            SET name = ?, category = ?, description_en = ?, description_gu = ?,
                description_hi = ?, price_label = ?, selling_points_json = ?,
                primary_asset_id = ?, is_active = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                payload.name if payload.name is not None else current["name"],
                payload.category if payload.category is not None else current["category"],
                payload.description_en
                if payload.description_en is not None
                else current["description_en"],
                payload.description_gu
                if payload.description_gu is not None
                else current["description_gu"],
                payload.description_hi
                if payload.description_hi is not None
                else current["description_hi"],
                payload.price_label if payload.price_label is not None else current["price_label"],
                json.dumps(
                    payload.selling_points
                    if payload.selling_points is not None
                    else current["selling_points"],
                    ensure_ascii=False,
                ),
                payload.primary_asset_id
                if payload.primary_asset_id is not None
                else current["primary_asset_id"],
                1
                if (payload.is_active if payload.is_active is not None else current["is_active"])
                else 0,
                now,
                product_id,
            ),
        )
    return get_product(conn, product_id)


def list_context_profiles(conn: sqlite3.Connection) -> list[dict[str, object]]:
    rows = conn.execute("SELECT * FROM context_profiles ORDER BY created_at ASC").fetchall()
    return [dict(r) for r in rows]


def create_context_profile(
    conn: sqlite3.Connection, payload: ContextProfileCreate
) -> dict[str, object]:
    ctx_id = f"ctx-{uuid.uuid4().hex[:10]}"
    now = _utc_now()
    with conn:
        conn.execute(
            """
            INSERT INTO context_profiles (
                id, brand_id, title, profile_type, continuity_notes, reference_asset_id, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ctx_id,
                DEFAULT_BRAND_ID,
                payload.title,
                payload.profile_type,
                payload.continuity_notes,
                payload.reference_asset_id,
                now,
            ),
        )
    row = conn.execute("SELECT * FROM context_profiles WHERE id = ?", (ctx_id,)).fetchone()
    assert row is not None
    return dict(row)


def list_members(conn: sqlite3.Connection) -> list[dict[str, object]]:
    rows = conn.execute("SELECT * FROM family_members ORDER BY id ASC").fetchall()
    return [{**dict(r), "is_active": bool(r["is_active"])} for r in rows]


def create_member(conn: sqlite3.Connection, payload: FamilyMemberCreate) -> dict[str, object]:
    member_id = f"member-{uuid.uuid4().hex[:8]}"
    with conn:
        conn.execute(
            """
            INSERT INTO family_members (id, name, account_label, color_tag, is_active)
            VALUES (?, ?, ?, ?, 1)
            """,
            (member_id, payload.name, payload.account_label, payload.color_tag),
        )
    row = conn.execute("SELECT * FROM family_members WHERE id = ?", (member_id,)).fetchone()
    assert row is not None
    return {**dict(row), "is_active": bool(row["is_active"])}
