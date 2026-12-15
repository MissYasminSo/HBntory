from os import stat

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from database import models
from database.database_engine import engine
from backoffice.api.schemas import StockCreate, StockUpdate, StockResponse
from backoffice.api.security import require_common_user


router = APIRouter(
    prefix="/stock",
    tags=["Stocks"]
)


@router.get("s")
async def get_all_stocks(user_id: int = Depends(require_common_user)) -> list[StockResponse]:
    with Session(engine) as session:
        query=select(
                models.stock.id,
                models.stock.product_id,
                models.stock.branch_id,
                models.stock.quantity,
                models.stock.created_at,
                models.stock.last_updated,
                ).where(models.stock.deleted_at.is_(None))
        stocks = session.execute(query).mappings().all()

    if not stocks:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No stock found")

    return [StockResponse(**stock) for stock in stocks]


@router.get("s/branch/{branch_id}")
async def get_all_branch_stocks(branch_id: int, user_id: int = Depends(require_common_user)) -> list[StockResponse]:
    with Session(engine) as session:
        query=select(
            models.stock.id,
            models.stock.product_id,
            models.stock.branch_id,
            models.stock.quantity,
            models.stock.created_at,
            models.stock.last_updated,
            ).where(models.stock.deleted_at.is_(None)).where(models.stock.branch_id == branch_id)
        stocks = session.execute(query).mappings().all()

    if not stocks:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No stock found")

    return [StockResponse(**stock) for stock in stocks]


@router.get("/{stock_id}")
async def get_single_stock(stock_id: int, user_id: int = Depends(require_common_user)) -> StockResponse:
    with Session(engine) as session:
        query=select(
            models.stock.id,
            models.stock.product_id,
            models.stock.branch_id,
            models.stock.quantity,
            models.stock.created_at,
            models.stock.last_updated,
            ).where(models.stock.id==stock_id).where(models.stock.deleted_at.is_(None))
        stock = session.execute(query).mappings().one_or_none()

    if not stock:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="stock not found")
    
    return StockResponse(**stock)


@router.post("")
async def create_stock(stock: StockCreate, user_id: int = Depends(require_common_user)) -> StockResponse:
    with Session(engine) as session:
        account = session.get(models.user, user_id)
        if not account or account.deleted_at:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid user")

        if not account.branch or account.branch.name == "admin":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="branch not found")

        product = session.get(models.product, stock.product_id)

        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="product not found")

        if stock.quantity < 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="stock is less than 0")

        new_stock = models.stock(
            branch_id = account.branch_id,
            product_id = stock.product_id,
            quantity = stock.quantity
        )

        try:
            session.add(new_stock)
            session.commit()
            session.refresh(new_stock)
        except IntegrityError:
            session.rollback()
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="stock for this product already exists in this branch.")

        return StockResponse(
            id=new_stock.id,
            branch_id=new_stock.branch_id,
            product_id=new_stock.product_id,
            quantity=new_stock.quantity,
            created_at=new_stock.created_at,
            last_updated=new_stock.last_updated
        )

@router.put("/{stock_id}")
def update_stock(stock_id: int, stock_info: StockUpdate, user_id: int = Depends(require_common_user)) -> StockResponse:
    with Session(engine) as session:
        account = session.get(models.user, user_id)
        if not account or account.deleted_at:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid user")

        stock = session.get(models.stock, stock_id)
        if not stock or stock.deleted_at:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="stock not found")

        if account.branch_id != stock.branch_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="you can only manage stocks in your own branch")

        if stock.quantity < 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="stock is less than 0")

        stock.quantity = stock_info.quantity

        session.commit()
        session.refresh(stock)

        return StockResponse(
            id=stock.id,
            product_id=stock.product_id,
            branch_id=stock.branch_id,
            quantity=stock.quantity,
            created_at=stock.created_at,
            last_updated=stock.last_updated
        )


@router.delete("/{stock_id}")
def delete_stock(stock_id: int, user_id: int = Depends(require_common_user)):
    with Session(engine) as session:
        account = session.get(models.user, user_id)

        if not account or account.deleted_at:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid user")

        stock = session.get(models.stock, stock_id)

        if not stock or stock.deleted_at:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="stock not found")

        if account.branch_id != stock.branch_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="you can only manage stocks in your own branch"
            )

        stock.deleted_at = func.now()
        session.commit()

        return {"message": "stock deleted"}
