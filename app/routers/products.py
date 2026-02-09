from fastapi import APIRouter, HTTPException
from app.db import db

router = APIRouter(prefix="/products", tags=["products"])

@router.get("")
async def list_products():
    items = await db.products.find({}, {"_id": 0}).to_list(200)
    return items

@router.get("/{product_id}")
async def get_product(product_id: str):
    item = await db.products.find_one({"id": product_id}, {"_id": 0})
    if not item:
        raise HTTPException(status_code=404, detail="Product not found")
    return item
