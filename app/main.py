"""Legacy single-process API composition retained for compatibility and tests."""
from fastapi import FastAPI
from app.routers import authentication, deliveries, stock_bales, wallet

app = FastAPI(
    title="RePlast API",
    version="1.1.0",
    description="Lab learning API for authentication, deliveries, stock, bales and collector wallets.",
)

app.include_router(authentication.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(deliveries.router, prefix="/api/v1", tags=["Deliveries"])
app.include_router(stock_bales.router, prefix="/api/v1", tags=["Stock & Bales"])
app.include_router(wallet.router, prefix="/api/v1", tags=["Wallet"])
