from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import insert, select, func
from sqlalchemy.exc import IntegrityError
from database import models
from database.database_engine import engine
from pydantic import BaseModel

# put search path to parent dir
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backoffice.security import get_hashed_password


app = FastAPI()


@app.get("/branches")
async def get_all_branches():
    with Session(engine) as session:
        query=select(models.Branch)
        branches = session.execute(query).mappings().all()
    if branches is None:
        raise HTTPException(status_code=404, detail="No branches found")
    return branches


@app.get("/branch/{user_id}")
async def get_single_branch(branch_id: int):
    with Session(engine) as session:
        query=select(models.Branch).where(models.Branch.id==branch_id)
        branch = session.execute(query).mappings().all()

    if branch is None:
        raise HTTPException(status_code=404, detail="Branch not found")
    return branch


@app.get("/roles")
async def get_all_roles():
    with Session(engine) as session:
        query=select(models.Role)
        roles = session.execute(query).mappings().all()
    if roles is None:
        raise HTTPException(status_code=404, detail="No roles found")
    return roles


@app.get("/role/{role_id}")
async def get_single_role(role_id: int):
    with Session(engine) as session:
        query=select(models.Role).where(models.Role.id==role_id)
        role = session.execute(query).mappings().all()

    if role is None:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@app.get("/users")
async def get_all_users():
    with Session(engine) as session:
        query=select(
            models.User.id,
            models.User.username,
            models.User.role_id,
            models.User.branch_id,
            ).where(models.User.deleted_at.is_(None))
        users = session.execute(query).mappings().all()
    if users is None:
        raise HTTPException(status_code=404, detail="No users found")
    return users


@app.get("/user/{user_id}")
async def get_single_user(user_id: int):
    with Session(engine) as session:
        query=select(
            models.User.id,
            models.User.username,
            models.User.role_id,
            models.User.branch_id,
            ).where(models.User.id==user_id).where(models.User.deleted_at.is_(None))
        user = session.execute(query).mappings().all()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


class UserCreate(BaseModel):
    username: str
    password: str
    branch_id: int
    role_id: int = 2


@app.post("/user")
async def create_user(user: UserCreate):
    with Session(engine) as session:
        query = select(models.Branch).where(models.Branch.id == user.branch_id)
        branch = session.scalar(query)
        admin_query = select(models.Branch).where(models.Branch.name == "admin")
        admin_branch = session.scalar(admin_query)
        if branch is None or user.branch_id == admin_branch.id:
            raise HTTPException(status_code=404, detail="Branch not found")

        query = select(models.Role).where(models.Role.id == user.role_id)
        role = session.scalar(query)
        admin_query = select(models.Role).where(models.Role.name == "admin")
        admin_role = session.scalar(admin_query)
        if role is None or user.role_id == admin_role.id:
            raise HTTPException(status_code=404, detail="Role not found")

        query = select(models.User).where(models.User.username == user.username)
        exsisting_user = session.scalar(query)
        if exsisting_user:
            raise HTTPException(status_code=400, detail="Username taken")

        new_user = models.User(
            username = user.username,
            password = get_hashed_password(user.password),
            role_id = user.role_id,
            branch_id = branch.id
        )

        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        return {
            "id": new_user.id,
            "username": new_user.username,
            "role_id": new_user.role_id,
            "branch_id": new_user.branch.id,
        }


class UserUpdate(BaseModel):
    username: str | None = None
    role_id: int | None = None
    branch_id: int | None = None
    password: str | None = None


@app.put("/user/{user_id}")
def update_user(user_id: int, user_info: UserUpdate):
    with Session(engine) as session:
        user = session.get(models.User, user_id)
        if user is None or user.deleted_at is not None:
            raise HTTPException(status_code=404, detail="User not found")

        if user_info.username is not None:
            if user_info.username != user.username:
                existing = session.scalar(
                    select(models.User).where(models.User.username == user_info.username)
                )
                if existing:
                    raise HTTPException(status_code=409, detail="Username already taken")
            user.username = user_info.username

        if user_info.role_id is not None:
            query = select(models.Role).where(models.Role.id == user_info.role_id)
            role = session.scalar(query)
            admin_query = select(models.Role).where(models.Role.name == "admin")
            admin_role = session.scalar(admin_query)
            if role is None or user_info.role_id == admin_role.id:
                raise HTTPException(status_code=404, detail="Role not found")
            user.role_id = role.id

        if user_info.branch_id is not None:
            query = select(models.Branch).where(models.Branch.id == user_info.branch_id)
            branch = session.scalar(query)
            admin_query = select(models.Branch).where(models.Branch.name == "admin")
            admin_branch = session.scalar(admin_query)
            if branch is None or user_info.branch_id == admin_branch.id:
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
            "role_id": user.role_id,
            "branch_id": user.branch_id,
        }


@app.delete("/user/{user_id}")
def delete_user(user_id: int):
    with Session(engine) as session:
        user = session.get(models.User, user_id)
        admin_query = select(models.Role).where(models.Role.name == "admin")
        admin_role = session.scalar(admin_query)
        admin_query = select(models.User).where(models.User.role_id == admin_role.id)
        admin_user = session.scalar(admin_query)
        if user is None or user.deleted_at is not None or user.role_id == admin_user.id:
            raise HTTPException(status_code=404, detail="User not found")

        user.deleted_at = func.now()

        session.commit()

        return {
            "message": "User deleted"
        }


@app.get("/stocks")
async def get_all_stocks():
    with Session(engine) as session:
        query=select(models.Stock).where(models.Stock.deleted_at.is_(None))
        branches = session.execute(query).mappings().all()
    if branches is None:
        raise HTTPException(status_code=404, detail="No branches found")
    return branches


@app.get("/stock/{stock_id}")
async def get_single_stock(stock_id: int):
    with Session(engine) as session:
        query=select(models.Stock).where(models.Stock.id==stock_id).where(models.Stock.deleted_at.is_(None))
        stock = session.execute(query).mappings().all()

    if stock is None:
        raise HTTPException(status_code=404, detail="Stock not found")
    return stock


class StockCreate(BaseModel):
    branch_id: int
    product_id: int
    quantity: int


@app.post("/stock")
async def create_stock(stock: StockCreate):
    with Session(engine) as session:
        query = select(models.Branch).where(models.Branch.id == stock.branch_id)
        branch = session.scalar(query)
        admin_query = select(models.Branch).where(models.Branch.name == "admin")
        admin_branch = session.scalar(admin_query)
        if branch is None or stock.branch_id == admin_branch.id:
            raise HTTPException(status_code=404, detail="Branch not found")

        query = select(models.Product).where(models.Product.id == stock.product_id)
        product = session.scalar(query)
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")

        if stock.quantity < 0:
            raise HTTPException(status_code=400, detail="Stock is less than 0")

        new_stock = models.Stock(
            branch_id = stock.branch_id,
            product_id = stock.product_id,
            quantity = stock.quantity
        )

        try:
            session.add(new_stock)
            session.commit()
            session.refresh(new_stock)
        except IntegrityError:
            session.rollback()
            raise HTTPException(
                status_code=409,
                detail="Stock for this product already exists in this branch.",
            )

        return {
            "id": new_stock.id,
            "branch_id": new_stock.branch_id,
            "product_id": new_stock.product_id,
            "quantity": new_stock.quantity
        }


class StockUpdate(BaseModel):
    quantity: int


@app.put("/stock/{user_id}")
def update_stock(stock_id: int, stock_info: StockUpdate):
    with Session(engine) as session:
        stock = session.get(models.Stock, stock_id)
        if stock is None or stock.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Stock not found")

        if stock.quantity < 0:
            raise HTTPException(status_code=400, detail="Stock is less than 0")

        stock.quantity = stock_info.quantity
        stock.last_updated = func.now()

        session.commit()
        session.refresh(stock)

        return {
            "id": stock.id,
            "branch_id": stock.branch_id,
            "product_id": stock.product_id,
            "quantity": stock.quantity
        }


@app.delete("/stock/{stock_id}")
def delete_stock(stock_id: int):
    with Session(engine) as session:
        stock = session.get(models.Stock, stock_id)
        if stock is None or stock.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Stock not found")

        stock.deleted_at = func.now()
        session.commit()

        return {
            "message": "User deleted"
        }
