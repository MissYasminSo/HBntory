from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import insert, select, func
from database import models
from database.database_engine import engine
from pydantic import BaseModel

# put search path to parent dir
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backoffice.security import get_hashed_password


app = FastAPI()


@app.get("/users")
async def get_all_users():
    with Session(engine) as session:
        query=select(
            models.User.id,
            models.User.username,
            models.User.role,
            models.Branch.name.label("branch_name"),
            ).join(models.User.branch).where(models.User.deleted_at.is_(None))
        users = session.execute(query).mappings().all()
    if not users:
        raise HTTPException(status_code=404, detail="No users found")
    return users


@app.get("/user/{user_id}")
async def get_single_user(user_id: int):
    with Session(engine) as session:
        query=select(
            models.User.id,
            models.User.username,
            models.User.role,
            models.Branch.name.label("branch_name"),
            ).join(models.User.branch).where(models.User.id==user_id).where(models.User.deleted_at.is_(None))
        user = session.execute(query).mappings().all()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


class UserCreate(BaseModel):
    username: str
    password: str
    branch_name: str
    role: str = "common"

@app.post("/user")
async def create_user(user: UserCreate):
    with Session(engine) as session:
        query = select(models.Branch).where(models.Branch.name == user.branch_name)
        branch = session.scalar(query)
        if not branch:
            raise HTTPException(status_code=404, detail="Branch not found")

        query = select(models.User).where(models.User.username == user.username)
        exsisting_user = session.scalar(query)
        if exsisting_user:
            raise HTTPException(status_code=400, detail="Username taken")

        new_user = models.User(
            username = user.username,
            password = get_hashed_password(user.password),
            role = user.role,
            branch_id = branch.id
        )

        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        return {
            "id": new_user.id,
            "username": new_user.username,
            "role": new_user.role,
            "branch_name": branch.name,
        }

class UserUpdate(BaseModel):
    username: str | None = None
    role: str | None = None
    branch_name: str | None = None
    password: str | None = None

@app.put("/user/{user_id}")
def update_user(user_id: int, user_info: UserUpdate):
    with Session(engine) as session:
        user = session.get(models.User, user_id)
        if not user or user.deleted_at is not None:
            raise HTTPException(status_code=404, detail="User not found")

        if user_info.username is not None:
            if user_info.username != user.username:
                existing = session.scalar(
                    select(models.User).where(models.User.username == user_info.username)
                )
                if existing:
                    raise HTTPException(status_code=409, detail="Username already taken")
            user.username = user_info.username

        if user_info.role is not None:
            user.role = user_info.role

        if user_info.branch_name is not None:
            query = select(models.Branch).where(models.Branch.name == user_info.branch_name)
            branch = session.scalar(query)
            if not branch:
                raise HTTPException(status_code=404, detail="Branch not found")
            user.branch_id = branch.id

        if user_info.password is not None:
            user.password = get_hashed_password(user_info.password)
        user.last_updated = func.now()

        session.commit()
        session.refresh(user)

        return {
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "branch_name": user.branch.name,
        }

@app.delete("/user/{user_id}")
def delete_user(user_id: int):
    with Session(engine) as session:
        user = session.get(models.User, user_id)
        if not user or user.deleted_at is not None:
            raise HTTPException(status_code=404, detail="User not found")

        user.deleted_at = func.now()

        session.commit()

        return {
            "message": "User deleted"
        }
