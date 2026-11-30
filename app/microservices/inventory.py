from fastapi import FastAPI

from app.routers import stock_bales as inventory_router

app = FastAPI(title="RePlast Inventory Service", version="1.0.0")
app.include_router(inventory_router.router, prefix="/api/v1", tags=["Inventory"])


@app.get("/health", tags=["Health"])
def health():
    return {"service": "inventory", "status": "ok"}
