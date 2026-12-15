from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from database import models
from database.database_engine import engine
from backoffice.api.schemas import stockCreate, stockUpdate
from backoffice.api.security import require_common_user


router = APIRouter(
    prefix="/stock",
    tags=["Stocks"]
)


@router.get("s")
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


@router.get("s/branch/{branch_id}")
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


@router.get("/{stock_id}")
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


@router.post("")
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


@router.put("/{stock_id}")
def update_stock(stock_id: int, stock_info: stockUpdate, user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        account = session.get(models.user, user_id)
        if not account or account.deleted_at:
            raise HTTPException(status_code=401, detail="Invalid user")

        stock = session.get(models.stock, stock_id)
        if not stock or stock.deleted_at:
            raise HTTPException(status_code=404, detail="stock not found")

        if account.branch_id != stock.branch_id:
            raise HTTPException(
                status_code=403,
                detail="You can only manage stocks in your own branch"
            )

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


@router.delete("/{stock_id}")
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

