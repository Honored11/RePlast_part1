from fastapi import FastAPI

from app.routers import authentication as authentication_router

app = FastAPI(title="RePlast Authentication Service", version="1.0.0")
app.include_router(authentication_router.router, prefix="/api/v1", tags=["Authentication"])


@app.get("/health", tags=["Health"])
def health():
    return {"service": "authentication", "status": "ok"}
