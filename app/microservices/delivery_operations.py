"""HTTP integrations used by the independently deployed deliveries service."""
import os

import httpx

from app.schemas import DeliveryStatus
from app.services import utc_now


async def confirm_delivery_across_services(delivery: dict):
    if delivery["status"] != DeliveryStatus.PENDING:
        return None

    inventory_url = os.getenv("INVENTORY_SERVICE_URL", "http://127.0.0.1:8003").rstrip("/")
    wallet_url = os.getenv("WALLET_SERVICE_URL", "http://127.0.0.1:8004").rstrip("/")

    async with httpx.AsyncClient(timeout=5.0) as client:
        for index, item in enumerate(delivery["items"]):
            response = await client.post(
                f"{inventory_url}/api/v1/internal/stock/adjustments",
                json={
                    "adjustment_id": f"{delivery['id']}:{index}",
                    "buy_back_point_id": str(delivery["buy_back_point_id"]),
                    "material_type": item["material_type"],
                    "weight_kg": item["weight_kg"],
                },
            )
            response.raise_for_status()

        response = await client.post(
            f"{wallet_url}/api/v1/internal/wallets/{delivery['collector_id']}/credits",
            json={
                "delivery_id": str(delivery["id"]),
                "amount_xaf": delivery["total_amount_xaf"],
            },
        )
        response.raise_for_status()

    delivery["status"] = DeliveryStatus.CONFIRMED
    delivery["confirmed_at"] = utc_now()
    return delivery
