from fastapi import FastAPI
from .routers.auth import router as auth_router
from app.routers.products import router as products_router

app = FastAPI(title="SporeX API", version="1.0.0")

@app.get("/health")
async def health():
    return {"status": "ok"}

app.include_router(auth_router)


app.include_router(products_router)
