"""STOCK & BALES MODULE — stock overview and bale lifecycle in one domain module."""
from uuid import UUID
from fastapi import APIRouter, HTTPException, Query, status
from app.schemas import StockListOut, StockAdjustmentIn, BaleCreate, BaleReplace, BaleOut, BaleListOut, BaleStatus
from app.stores import stock, bales
from app.services import create_bale

router = APIRouter()

# STOCK ENDPOINT
@router.get("/stock", response_model=StockListOut)
def get_stock():
    return {"stock": stock.list()}

@router.post("/internal/stock/adjustments", status_code=status.HTTP_204_NO_CONTENT, include_in_schema=False)
def add_stock_adjustment(payload: StockAdjustmentIn):
    stock.add_weight(
        payload.buy_back_point_id,
        payload.material_type.value,
        payload.weight_kg,
        adjustment_id=payload.adjustment_id,
    )
    return None

# BALE ENDPOINTS
@router.get("/bales", response_model=BaleListOut)
def list_bales(limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0)):
    rows = sorted(bales.list(), key=lambda x: x["created_at"], reverse=True)
    return {"bales": rows[offset:offset+limit], "total": len(rows), "limit": limit, "offset": offset}

@router.post("/bales", response_model=BaleOut, status_code=status.HTTP_201_CREATED)
def add_bale(payload: BaleCreate):
    record = create_bale(payload.model_dump())
    if record is None:
        raise HTTPException(422, "Insufficient stock for the requested bale")
    return record

@router.get("/bales/{bale_id}", response_model=BaleOut)
def get_bale(bale_id: UUID):
    record = bales.get(bale_id)
    if record is None:
        raise HTTPException(404, f"Bale with id {bale_id} not found")
    return record

@router.put("/bales/{bale_id}", response_model=BaleOut)
def replace_bale(bale_id: UUID, payload: BaleReplace):
    current = bales.get(bale_id)
    if current is None:
        raise HTTPException(404, f"Bale with id {bale_id} not found")
    if current["status"] != BaleStatus.AVAILABLE:
        raise HTTPException(422, "Only available bales can be replaced")
    return bales.replace(bale_id, {**current, **payload.model_dump()})

@router.delete("/bales/{bale_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bale(bale_id: UUID):
    if bales.delete(bale_id) is None:
        raise HTTPException(404, f"Bale with id {bale_id} not found")
    return None

@router.post("/bales/{bale_id}/reserve", response_model=BaleOut)
def reserve_bale(bale_id: UUID, recycler_id: UUID):
    record = bales.get(bale_id)
    if record is None:
        raise HTTPException(404, f"Bale with id {bale_id} not found")
    if record["status"] != BaleStatus.AVAILABLE:
        raise HTTPException(422, "Bale is not available")
    record["status"] = BaleStatus.RESERVED
    record["reserved_by_recycler_id"] = recycler_id
    return record
