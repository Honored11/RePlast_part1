"""In-memory repositories. Replace these implementations with database adapters in a later lab."""
from collections import defaultdict
from uuid import UUID, uuid4
from app.schemas import DeliveryStatus, BaleStatus

# DELIVERY MODULE STORE
class DeliveryStore:
    def __init__(self): self.records: dict[UUID, dict] = {}
    def add(self, record: dict) -> dict:
        self.records[record["id"]] = record
        return record
    def list(self) -> list[dict]: return list(self.records.values())
    def get(self, resource_id: UUID): return self.records.get(resource_id)
    def replace(self, resource_id: UUID, record: dict):
        if resource_id not in self.records: return None
        self.records[resource_id] = record
        return record
    def delete(self, resource_id: UUID): return self.records.pop(resource_id, None)

# STOCK MODULE STORE
class StockStore:
    def __init__(self):
        self.quantities = defaultdict(float)
        self.applied_adjustments: set[str] = set()
    def add_weight(self, point_id: UUID, material: str, weight: float, adjustment_id: str | None = None):
        if adjustment_id is not None and adjustment_id in self.applied_adjustments:
            return
        self.quantities[(point_id, material)] += weight
        if adjustment_id is not None:
            self.applied_adjustments.add(adjustment_id)
    def list(self):
        return [{"buy_back_point_id": point, "material_type": material, "weight_kg": weight}
                for (point, material), weight in self.quantities.items()]
    def subtract_weight(self, point_id: UUID, material: str, weight: float):
        key = (point_id, material)
        if self.quantities[key] < weight: return False
        self.quantities[key] -= weight
        return True

# BALE MODULE STORE
class BaleStore:
    def __init__(self): self.records: dict[UUID, dict] = {}
    def add(self, record): self.records[record["id"]] = record; return record
    def list(self): return list(self.records.values())
    def get(self, resource_id): return self.records.get(resource_id)
    def replace(self, resource_id, record):
        if resource_id not in self.records: return None
        self.records[resource_id] = record; return record
    def delete(self, resource_id): return self.records.pop(resource_id, None)

# WALLET MODULE STORE — balances are demo data and are reset when the process restarts.
class WalletStore:
    def __init__(self):
        self.balances: dict[UUID, int] = defaultdict(int)
        self.payouts: dict[UUID, list[dict]] = defaultdict(list)
        self.applied_credits: set[UUID] = set()
    def credit(self, collector_id: UUID, amount: int, transaction_id: UUID | None = None):
        if transaction_id is not None and transaction_id in self.applied_credits:
            return
        self.balances[collector_id] += amount
        if transaction_id is not None:
            self.applied_credits.add(transaction_id)
    def debit(self, collector_id: UUID, amount: int):
        if self.balances[collector_id] < amount: return False
        self.balances[collector_id] -= amount; return True

# Shared store instances for this single-process Lab 2 exercise.
deliveries = DeliveryStore()
stock = StockStore()
bales = BaleStore()
wallets = WalletStore()


# AUTHENTICATION STORE — demo users and opaque sessions held in memory.
class AuthStore:
    def __init__(self):
        self.users_by_email: dict[str, dict] = {}
        self.sessions: dict[str, UUID] = {}
    def add_user(self, user: dict):
        self.users_by_email[user["email"]] = user
        return user
    def get_user_by_email(self, email: str):
        return self.users_by_email.get(email.lower())
    def get_user_by_id(self, user_id: UUID):
        return next((u for u in self.users_by_email.values() if u["id"] == user_id), None)
    def add_session(self, token: str, user_id: UUID):
        self.sessions[token] = user_id
    def get_session_user(self, token: str):
        user_id = self.sessions.get(token)
        return self.get_user_by_id(user_id) if user_id else None

auth = AuthStore()
