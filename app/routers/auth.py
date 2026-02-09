from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import datetime
from bson import ObjectId

from ..db import users_col
from ..core.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

class RegisterIn(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

def user_out(u: dict) -> dict:
    return {"id": str(u["_id"]), "name": u["name"], "email": u["email"]}

@router.post("/register")
async def register(payload: RegisterIn):
    existing = await users_col.find_one({"email": payload.email})
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    doc = {
        "name": payload.name,
        "email": payload.email,
        "password_hash": hash_password(payload.password),
        "created_at": datetime.utcnow(),
        "settings": {
            "notifications": True,
            "dark_mode": False
        }
    }

    result = await users_col.insert_one(doc)
    doc["_id"] = result.inserted_id

    return {"success": True, "message": "Registered", "user": user_out(doc)}

@router.post("/login")
async def login(payload: LoginIn):
    user = await users_col.find_one({"email": payload.email})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": str(user["_id"]), "email": user["email"]})

    return {
        "success": True,
        "message": "Login successful",
        "token": token,
        "user": user_out(user)
    }
