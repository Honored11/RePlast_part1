"""Domain operations shared by route handlers; no HTTP concerns live here."""
from datetime import datetime, timezone
from uuid import uuid4
from app.schemas import DeliveryStatus, BaleStatus
from app.stores import deliveries, stock, wallets, bales

# Server-managed example prices (XAF per kg); clients cannot submit a price or total.
PRICE_PER_KG_XAF = {"PET": 300, "HDPE": 250, "LDPE": 200, "PP": 220, "MIXED": 150}

def utc_now(): return datetime.now(timezone.utc).replace(microsecond=0)

def create_delivery(payload: dict):
    total_weight = sum(item["weight_kg"] for item in payload["items"])
    total_amount = sum(round(item["weight_kg"] * PRICE_PER_KG_XAF[item["material_type"]]) for item in payload["items"])
    record = {"id": uuid4(), **payload, "total_weight_kg": round(total_weight, 2),
            "total_amount_xaf": total_amount, "status": DeliveryStatus.PENDING,
            "created_at": utc_now(), "confirmed_at": None}
    return deliveries.add(record)

def confirm_delivery(delivery):
    if delivery["status"] != DeliveryStatus.PENDING: return None
    # Confirmation applies the physical stock increase and collector wallet credit once.
    for item in delivery["items"]:
        stock.add_weight(delivery["buy_back_point_id"], item["material_type"], item["weight_kg"])
    wallets.credit(delivery["collector_id"], delivery["total_amount_xaf"])
    delivery["status"] = DeliveryStatus.CONFIRMED
    delivery["confirmed_at"] = utc_now()
    return delivery

def cancel_delivery(delivery):
    if delivery["status"] != DeliveryStatus.PENDING: return None
    delivery["status"] = DeliveryStatus.CANCELLED
    return delivery

def create_bale(payload):
    if not stock.subtract_weight(payload["buy_back_point_id"], payload["material_type"], payload["weight_kg"]):
        return None
    record = {"id": uuid4(), **payload, "status": BaleStatus.AVAILABLE,
            "reserved_by_recycler_id": None, "created_at": utc_now()}
    return bales.add(record)
