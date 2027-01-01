"""API routes for Product & Context Bible (US1)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from api.schemas_bible import (
    BrandProfileUpdate,
    ContextProfileCreate,
    FamilyMemberCreate,
    ProductItemCreate,
    ProductItemUpdate,
)
from core.deps import get_db
from services import bible_service

router = APIRouter(prefix="/api", tags=["bible"])


@router.get("/brand")
def get_brand(conn=Depends(get_db)):
    try:
        return bible_service.get_brand(conn)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.put("/brand")
def update_brand(payload: BrandProfileUpdate, conn=Depends(get_db)):
    try:
        return bible_service.update_brand(conn, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/products")
def list_products(
    category: str | None = Query(None),
    is_active: bool = Query(False),
    conn=Depends(get_db),
):
    return bible_service.list_products(conn, category=category, active_only=is_active)


@router.post("/products", status_code=201)
def create_product(payload: ProductItemCreate, conn=Depends(get_db)):
    return bible_service.create_product(conn, payload)


@router.put("/products/{product_id}")
def update_product(product_id: str, payload: ProductItemUpdate, conn=Depends(get_db)):
    try:
        return bible_service.update_product(conn, product_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/context")
def list_context(conn=Depends(get_db)):
    return bible_service.list_context_profiles(conn)


@router.post("/context", status_code=201)
def create_context(payload: ContextProfileCreate, conn=Depends(get_db)):
    return bible_service.create_context_profile(conn, payload)


@router.get("/members")
def list_members(conn=Depends(get_db)):
    return bible_service.list_members(conn)


@router.post("/members", status_code=201)
def create_member(payload: FamilyMemberCreate, conn=Depends(get_db)):
    return bible_service.create_member(conn, payload)
