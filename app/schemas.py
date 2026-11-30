"""Pydantic contracts: input models validate requests; output models whitelist fields."""
from datetime import datetime
from enum import Enum
from typing import Annotated
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

PositiveKg = Annotated[float, Field(gt=0, le=10000)]
PositiveXaf = Annotated[int, Field(gt=0, le=100000000)]

class MaterialType(str, Enum):
    PET = "PET"
    HDPE = "HDPE"
    LDPE = "LDPE"
    PP = "PP"
    MIXED = "MIXED"

class DeliveryStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"

class BaleStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    SOLD = "SOLD"

class PayoutStatus(str, Enum):
    REQUESTED = "REQUESTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PAID = "PAID"

class DeliveryLineIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    material_type: MaterialType
    weight_kg: PositiveKg

class DeliveryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    collector_id: UUID
    buy_back_point_id: UUID
    items: list[DeliveryLineIn] = Field(min_length=1, max_length=20)
    notes: str | None = Field(default=None, max_length=300)

class DeliveryReplace(DeliveryCreate):
    pass

class DeliveryOut(BaseModel):
    id: UUID
    collector_id: UUID
    buy_back_point_id: UUID
    items: list[DeliveryLineIn]
    total_weight_kg: float
    total_amount_xaf: int
    status: DeliveryStatus
    notes: str | None = None
    created_at: datetime
    confirmed_at: datetime | None = None

class DeliveryListOut(BaseModel):
    deliveries: list[DeliveryOut]
    total: int
    limit: int
    offset: int

class StockOut(BaseModel):
    buy_back_point_id: UUID
    material_type: MaterialType
    weight_kg: float

class StockListOut(BaseModel):
    stock: list[StockOut]

class StockAdjustmentIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    adjustment_id: str = Field(min_length=1, max_length=100)
    buy_back_point_id: UUID
    material_type: MaterialType
    weight_kg: PositiveKg

class BaleCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    buy_back_point_id: UUID
    material_type: MaterialType
    weight_kg: PositiveKg
    asking_price_xaf: PositiveXaf

class BaleReplace(BaleCreate):
    pass

class BaleOut(BaseModel):
    id: UUID
    buy_back_point_id: UUID
    material_type: MaterialType
    weight_kg: float
    asking_price_xaf: int
    status: BaleStatus
    reserved_by_recycler_id: UUID | None = None
    created_at: datetime

class BaleListOut(BaseModel):
    bales: list[BaleOut]
    total: int
    limit: int
    offset: int

class PayoutCreate(BaseModel):
    amount_xaf: PositiveXaf
    method: str = Field(min_length=3, max_length=30)
    account_reference: str = Field(min_length=5, max_length=80)

class WalletCreditIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    delivery_id: UUID
    amount_xaf: PositiveXaf

class PayoutOut(BaseModel):
    id: UUID
    collector_id: UUID
    amount_xaf: int
    method: str
    status: PayoutStatus
    created_at: datetime

class WalletOut(BaseModel):
    collector_id: UUID
    balance_xaf: int
    payouts: list[PayoutOut]


# AUTHENTICATION CONTRACTS — registration, login and current-user response.
class UserRole(str, Enum):
    COLLECTOR = "COLLECTOR"
    OPERATOR = "OPERATOR"
    RECYCLER = "RECYCLER"
    ADMIN = "ADMIN"

class UserRegister(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=6, max_length=120)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=100)
    role: UserRole

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=6, max_length=120)
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: UserRole
    created_at: datetime

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
