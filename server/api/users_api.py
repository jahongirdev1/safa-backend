from server.models.user_model import UserCreate, UserDB
from fastapi import APIRouter, HTTPException
from server.core.db import db

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserDB)
async def create_user(user: UserCreate):
    query = """
        INSERT INTO users (name, email, password)
        VALUES ($1, $2, crypt($3, gen_salt('bf')))
        RETURNING id, name, email
    """
    row = await db.fetchrow(query, user.name, user.email, user.password)
    return dict(row)


@router.get("/", response_model=list[UserDB])
async def get_users():
    rows = await db.fetch("SELECT id, name, email FROM users")
    return [dict(r) for r in rows]


@router.get("/{user_id}", response_model=UserDB)
async def get_user(user_id: int):
    row = await db.fetchrow("SELECT id, name, email FROM users WHERE id=$1", user_id)
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return dict(row)


@router.delete("/{user_id}")
async def delete_user(user_id: int):
    res = await db.execute("DELETE FROM users WHERE id=$1", user_id)
    if res == "DELETE 0":
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}
