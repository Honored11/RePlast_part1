"""WALLET MODULE — balance read and simulated payout request."""
from uuid import UUID, uuid4
from fastapi import APIRouter, HTTPException, status
from app.schemas import WalletOut, WalletCreditIn, PayoutCreate, PayoutOut, PayoutStatus
from app.stores import wallets
from app.services import utc_now
router = APIRouter()

@router.post("/internal/wallets/{collector_id}/credits", status_code=status.HTTP_204_NO_CONTENT, include_in_schema=False)
def credit_wallet(collector_id: UUID, payload: WalletCreditIn):
    wallets.credit(collector_id, payload.amount_xaf, transaction_id=payload.delivery_id)
    return None

@router.get("/wallets/{collector_id}", response_model=WalletOut)
def get_wallet(collector_id: UUID):
    payouts = wallets.payouts[collector_id]
    return {"collector_id": collector_id, "balance_xaf": wallets.balances[collector_id], "payouts": payouts}

@router.post("/wallets/{collector_id}/payouts", response_model=PayoutOut, status_code=status.HTTP_201_CREATED)
def request_payout(collector_id: UUID, payload: PayoutCreate):
    if not wallets.debit(collector_id, payload.amount_xaf):
        raise HTTPException(422, "Insufficient wallet balance")
    record = {"id": uuid4(), "collector_id": collector_id, **payload.model_dump(),
              "status": PayoutStatus.REQUESTED, "created_at": utc_now()}
    wallets.payouts[collector_id].append(record)
    return record
