from operator import mod
from fastapi import FastAPI, HTTPException, Response, Cookie, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, query
from sqlalchemy import insert, select, func, update
from sqlalchemy.exc import IntegrityError
from database import models
from database.database_engine import engine
from pydantic import BaseModel
from datetime import datetime, timezone, timedelta

# put search path to parent dir
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backoffice.security import get_hashed_password, verify_password, generate_session_token, hash_session_token, validate_session, get_current_user, require_admin, require_common_user


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/branches")
async def get_all_branches(user_id: int = Depends(get_current_user)):
    with Session(engine) as session:
        query=select(
            models.branch.id,
            models.branch.name,
            )
        branches = session.execute(query).mappings().all()
    if not branches:
        raise HTTPException(status_code=404, detail="No branches found")
    return branches


@app.get("/branch/{branch_id}")
async def get_single_branch(branch_id: int, user_id: int = Depends(get_current_user)):
    with Session(engine) as session:
        query=select(models.branch).where(models.branch.id==branch_id)
        branch = session.execute(query).mappings().all()

    if not branch:
        raise HTTPException(status_code=404, detail="branch not found")
    return branch


@app.get("/roles")
async def get_all_roles(user_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query=select(
            models.role.id,
            models.role.name,
            )
        roles = session.execute(query).mappings().all()
    if not roles:
        raise HTTPException(status_code=404, detail="No roles found")
    return roles


@app.get("/role/{role_id}")
async def get_single_role(role_id: int, user_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query=select(models.role).where(models.role.id==role_id)
        role = session.execute(query).mappings().all()

    if not role:
        raise HTTPException(status_code=404, detail="role not found")
    return role


@app.get("/users")
async def get_all_users(user_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query=select(
            models.user.id,
            models.user.username,
            models.user.role_id,
            models.user.branch_id,
            models.user.created_at,
            models.user.last_updated,
            ).where(models.user.deleted_at.is_(None))
        users = session.execute(query).mappings().all()
    if not users:
        raise HTTPException(status_code=404, detail="No users found")
    return users


class userCreate(BaseModel):
    username: str
    password: str
    branch_id: int
    role_id: int = 2


@app.post("/user")
async def create_user(user: userCreate, user_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query = select(models.branch).where(models.branch.id == user.branch_id)
        branch = session.scalar(query)
        admin_query = select(models.branch).where(models.branch.name == "admin")
        admin_branch = session.scalar(admin_query)
        if not branch or (
            admin_branch
            and user.branch_id == admin_branch.id
        ):
            raise HTTPException(status_code=404, detail="branch not found")

        query = select(models.role).where(models.role.id == user.role_id)
        role = session.scalar(query)
        admin_query = select(models.role).where(models.role.name == "admin")
        admin_role = session.scalar(admin_query)
        if not role or (
            admin_role
            and user.role_id == admin_role.id
        ):
            raise HTTPException(status_code=404, detail="role not found")

        query = select(models.user).where(models.user.username == user.username)
        exsisting_user = session.scalar(query)
        if exsisting_user:
            raise HTTPException(status_code=400, detail="username taken")

        new_user = models.user(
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


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/user/login")
def login(credentials: LoginRequest, response: Response):
    with Session(engine) as session:
        query = select(models.user).where(models.user.username == credentials.username).where(models.user.deleted_at.is_(None))
        account = session.scalar(query)

        if not account or not verify_password(
            credentials.password,
            account.password
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        token = generate_session_token()
        token_hash = hash_session_token(token)
        token_validity_hours = 10

        new_session = models.user_session(
            user_id=account.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=token_validity_hours)
        )

        session.add(new_session)
        session.commit()

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=token_validity_hours * 60 * 60
    )

    return {"message": "Login successful"}


@app.post("/user/logout-all")
def logout_all(response: Response, session_token: str | None = Cookie(default=None, include_in_schema=False), user_id: int = Depends(get_current_user)):
    if session_token is None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    user_id = validate_session(session_token)

    with Session(engine) as session:
        session.execute(
            update(models.user_session)
            .where(
                models.user_session.user_id == user_id,
                models.user_session.revoked_at.is_(None)
            )
            .values(
                revoked_at=datetime.now(timezone.utc)
            )
        )

        session.commit()

    response.delete_cookie(
        key="session_token",
        httponly=True,
        secure=True,
        samesite="lax"
    )

    return {"message": "All sessions revoked"}


@app.get("/user/me")
def get_me(session_token: str | None = Cookie(default=None, include_in_schema=False), user_id: int = Depends(get_current_user)):
    if session_token is None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    user_id = validate_session(session_token)

    with Session(engine) as session:
        account = session.get(models.user, user_id)

        if account is None or account.deleted_at is not None:
            raise HTTPException(
                status_code=401,
                detail="User not found or inactive"
            )

        return {
            "id": account.id,
            "username": account.username,
            "role_id": account.role_id,
            "branch_id": account.branch_id
        }


class userUpdate(BaseModel):
    username: str | None = None
    role_id: int | None = None
    branch_id: int | None = None
    password: str | None = None


@app.put("/user/{user_id}")
def update_user(user_id: int, user_info: userUpdate, admin_id: int = Depends(require_admin)):
    with Session(engine) as session:
        user = session.get(models.user, user_id)
        if not user or user.deleted_at:
            raise HTTPException(status_code=404, detail="user not found")

        if user_info.username:
            if user_info.username != user.username:
                existing = session.scalar(
                    select(models.user).where(models.user.username == user_info.username)
                )
                if existing:
                    raise HTTPException(status_code=409, detail="username already taken")
            user.username = user_info.username

        if user_info.role_id:
            query = select(models.role).where(models.role.id == user_info.role_id)
            role = session.scalar(query)
            admin_query = select(models.role).where(models.role.name == "admin")
            admin_role = session.scalar(admin_query)
            if not role or (
                admin_role
                and (user_info.role_id == admin_role.id
                or user.role_id == admin_role.id)
            ):
                raise HTTPException(status_code=404, detail="role not found")
            user.role_id = role.id

        if user_info.branch_id:
            query = select(models.branch).where(models.branch.id == user_info.branch_id)
            branch = session.scalar(query)
            admin_query = select(models.branch).where(models.branch.name == "admin")
            admin_branch = session.scalar(admin_query)
            if not branch or (
                admin_branch
                and user_info.branch_id == admin_branch.id
            ):
                raise HTTPException(status_code=404, detail="branch not found")
            user.branch_id = branch.id

        if user_info.password:
            user.password = get_hashed_password(user_info.password)

        session.commit()
        session.refresh(user)

        return {
            "id": user.id,
            "username": user.username,
            "role_id": user.role_id,
            "branch_id": user.branch_id,
        }


@app.get("/user/{user_id}")
async def get_single_user(user_id: int, admin_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query=select(
            models.user.id,
            models.user.username,
            models.user.role_id,
            models.user.branch_id,
            models.user.created_at,
            models.user.last_updated,
            ).where(models.user.id==user_id).where(models.user.deleted_at.is_(None))
        user = session.execute(query).mappings().all()

    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    return user


@app.delete("/user/{user_id}")
def delete_user(user_id: int, admin_id: int = Depends(require_admin)):
    with Session(engine) as session:
        user = session.get(models.user, user_id)
        admin_query = select(models.role).where(models.role.name == "admin")
        admin_role = session.scalar(admin_query)
        if admin_role:
            admin_query = select(models.user).where(
                models.user.role_id == admin_role.id
            )
        admin_user = session.scalar(admin_query)
        if not user or user.deleted_at or (
            admin_user
            and user.role_id == admin_user.id
        ):
            raise HTTPException(status_code=404, detail="user not found")

        user.deleted_at = func.now()

        session.commit()

        return {
            "message": "user deleted"
        }


@app.get("/stocks")
async def get_all_stocks(user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        query=select(
                models.stock.id,
                models.stock.product_id,
                models.stock.branch_id,
                models.stock.quantity,
                models.stock.created_at,
                models.stock.last_updated,
                ).where(models.stock.deleted_at.is_(None))
        branches = session.execute(query).mappings().all()
    if not branches:
        raise HTTPException(status_code=404, detail="No stock found")
    return branches


@app.get("/stocks/branch/{branch_id}")
async def get_all_branch_stocks(branch_id: int, user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        query=select(
            models.stock.id,
            models.stock.product_id,
            models.stock.branch_id,
            models.stock.quantity,
            models.stock.created_at,
            models.stock.last_updated,
            ).where(models.stock.deleted_at.is_(None)).where(models.stock.branch_id == branch_id)
        branches = session.execute(query).mappings().all()
    if not branches:
        raise HTTPException(status_code=404, detail="No stock found")
    return branches


@app.get("/stock/{stock_id}")
async def get_single_stock(stock_id: int, user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        query=select(
            models.stock.id,
            models.stock.product_id,
            models.stock.branch_id,
            models.stock.quantity,
            models.stock.created_at,
            models.stock.last_updated,
            ).where(models.stock.id==stock_id).where(models.stock.deleted_at.is_(None))
        stock = session.execute(query).mappings().all()

    if not stock:
        raise HTTPException(status_code=404, detail="stock not found")
    return stock


class stockCreate(BaseModel):
    branch_id: int
    product_id: int
    quantity: int


@app.post("/stock")
async def create_stock(stock: stockCreate, user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        query = select(models.branch).where(models.branch.id == stock.branch_id)
        branch = session.scalar(query)
        admin_query = select(models.branch).where(models.branch.name == "admin")
        admin_branch = session.scalar(admin_query)
        if not branch or (
            admin_branch
            and stock.branch_id == admin_branch.id
        ):
            raise HTTPException(status_code=404, detail="branch not found")

        query = select(models.product).where(models.product.id == stock.product_id)
        product = session.scalar(query)
        if not product:
            raise HTTPException(status_code=404, detail="product not found")

        if stock.quantity < 0:
            raise HTTPException(status_code=400, detail="stock is less than 0")

        new_stock = models.stock(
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
                detail="stock for this product already exists in this branch.",
            )

        return {
            "id": new_stock.id,
            "branch_id": new_stock.branch_id,
            "product_id": new_stock.product_id,
            "quantity": new_stock.quantity
        }


class stockUpdate(BaseModel):
    quantity: int


@app.put("/stock/{stock_id}")
def update_stock(stock_id: int, stock_info: stockUpdate, user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        stock = session.get(models.stock, stock_id)
        if not stock or stock.deleted_at:
            raise HTTPException(status_code=404, detail="stock not found")

        if stock.quantity < 0:
            raise HTTPException(status_code=400, detail="stock is less than 0")

        stock.quantity = stock_info.quantity

        session.commit()
        session.refresh(stock)

        return {
            "id": stock.id,
            "branch_id": stock.branch_id,
            "product_id": stock.product_id,
            "quantity": stock.quantity
        }


@app.delete("/stock/{stock_id}")
def delete_stock(stock_id: int, user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        stock = session.get(models.stock, stock_id)
        if not stock or stock.deleted_at:
            raise HTTPException(status_code=404, detail="stock not found")

        stock.deleted_at = func.now()
        session.commit()

        return {
            "message": "stock deleted"
        }
