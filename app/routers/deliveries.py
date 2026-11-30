"""DELIVERIES MODULE — collection and item-level delivery operations."""
from uuid import UUID
import httpx
from fastapi import APIRouter, HTTPException, Query, Request, status
from app.schemas import DeliveryCreate, DeliveryReplace, DeliveryOut, DeliveryListOut
from app.stores import deliveries
from app.services import create_delivery, confirm_delivery, cancel_delivery
from app.microservices.delivery_operations import confirm_delivery_across_services
router = APIRouter()

@router.get("/deleveries", response_model=DeliveryListOut)
def list_deleveries(limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0)):
    records = sorted(deliveries.list(), key=lambda item: item["created_at"], reverse=True)
    return {"deliveries": records[offset:offset+limit], "total": len(records), "limit": limit, "offset": offset}

@router.post("/deleveries", response_model=DeliveryOut, status_code=status.HTTP_201_CREATED)
def create_delevery(payload: DeliveryCreate):
    # The misspelling in the public path is retained by project requirement.
    return create_delivery(payload.model_dump())

@router.get("/deleveries/{delivery_id}", response_model=DeliveryOut)
def get_delevery(delivery_id: UUID):
    record = deliveries.get(delivery_id)
    if record is None: raise HTTPException(404, f"Delivery with id {delivery_id} not found")
    return record

@router.put("/deleveries/{delivery_id}", response_model=DeliveryOut)
def replace_delevery(delivery_id: UUID, payload: DeliveryReplace):
    current = deliveries.get(delivery_id)
    if current is None: raise HTTPException(404, f"Delivery with id {delivery_id} not found")
    if current["status"].value != "PENDING": raise HTTPException(422, "Only pending deliveries can be replaced")
    from app.services import PRICE_PER_KG_XAF
    replacement_data = payload.model_dump()
    updated_items = replacement_data["items"]
    updated = {**current, **replacement_data,
               "total_weight_kg": round(sum(item["weight_kg"] for item in updated_items), 2),
               "total_amount_xaf": sum(round(item["weight_kg"] * PRICE_PER_KG_XAF[item["material_type"]]) for item in updated_items)}
    return deliveries.replace(delivery_id, updated)

@router.delete("/deleveries/{delivery_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_delevery(delivery_id: UUID):
    if deliveries.delete(delivery_id) is None: raise HTTPException(404, f"Delivery with id {delivery_id} not found")
    return None

@router.post("/deleveries/{delivery_id}/confirm", response_model=DeliveryOut)
async def confirm_delevery(delivery_id: UUID, request: Request):
    record = deliveries.get(delivery_id)
    if record is None: raise HTTPException(404, f"Delivery with id {delivery_id} not found")
    if getattr(request.app.state, "microservice_mode", False):
        try:
            updated = await confirm_delivery_across_services(record)
        except httpx.HTTPStatusError as exc:
            raise HTTPException(503, f"Dependent service returned HTTP {exc.response.status_code}") from exc
        except httpx.RequestError as exc:
            raise HTTPException(503, "Inventory or wallet service is unavailable") from exc
    else:
        updated = confirm_delivery(record)
    if updated is None: raise HTTPException(422, "Only pending deliveries can be confirmed")
    return updated

@router.post("/deleveries/{delivery_id}/cancel", response_model=DeliveryOut)
def cancel_delevery(delivery_id: UUID):
    record = deliveries.get(delivery_id)
    if record is None: raise HTTPException(404, f"Delivery with id {delivery_id} not found")
    updated = cancel_delivery(record)
    if updated is None: raise HTTPException(422, "Only pending deliveries can be cancelled")
    return updated
