from fastapi import FastAPI

from app.routers import wallet as wallet_router

app = FastAPI(title="RePlast Wallet Service", version="1.0.0")
app.include_router(wallet_router.router, prefix="/api/v1", tags=["Wallet"])


@app.get("/health", tags=["Health"])
def health():
    return {"service": "wallet", "status": "ok"}
