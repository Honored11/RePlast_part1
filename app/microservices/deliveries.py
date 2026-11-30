from fastapi import FastAPI

from app.routers import deliveries as deliveries_router

app = FastAPI(title="RePlast Deliveries Service", version="1.0.0")
app.state.microservice_mode = True
app.include_router(deliveries_router.router, prefix="/api/v1", tags=["Deliveries"])


@app.get("/health", tags=["Health"])
def health():
    return {"service": "deliveries", "status": "ok"}
