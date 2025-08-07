"""
Simple authentication endpoints as Supabase alternative
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
import json
import os
from pathlib import Path
import hashlib
import uuid
from datetime import datetime

router = APIRouter()

# Simple file-based user storage (for development only)
USERS_FILE = Path("users.json")

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    created_at: str

def load_users():
    """Load users from JSON file"""
    if not USERS_FILE.exists():
        return {}
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    """Save users to JSON file"""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def hash_password(password: str) -> str:
    """Simple password hashing"""
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/register", response_model=UserResponse)
async def register_user(user: UserRegister):
    """Register a new user"""
    try:
        users = load_users()
        
        # Check if user already exists
        if user.email in users:
            raise HTTPException(status_code=400, detail="User already exists")
        
        # Create new user
        user_id = str(uuid.uuid4())
        users[user.email] = {
            "id": user_id,
            "email": user.email,
            "password": hash_password(user.password),
            "full_name": user.full_name,
            "created_at": datetime.now().isoformat()
        }
        
        save_users(users)
        
        return UserResponse(
            id=user_id,
            email=user.email,
            full_name=user.full_name,
            created_at=users[user.email]["created_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.post("/login", response_model=UserResponse)
async def login_user(user: UserLogin):
    """Login user"""
    try:
        users = load_users()
        
        if user.email not in users:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        stored_user = users[user.email]
        if stored_user["password"] != hash_password(user.password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        return UserResponse(
            id=stored_user["id"],
            email=stored_user["email"],
            full_name=stored_user["full_name"],
            created_at=stored_user["created_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")

@router.get("/users")
async def list_users():
    """List all users (for debugging)"""
    users = load_users()
    return {
        "total_users": len(users),
        "users": [
            {
                "email": email,
                "full_name": data["full_name"],
                "created_at": data["created_at"]
            }
            for email, data in users.items()
        ]
    }
