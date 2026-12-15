from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from database import models
from database.database_engine import engine
from backoffice.api.security import get_current_user


router = APIRouter(
    prefix="/branch",
    tags=["Branches"]
    )


@router.get("es")
def get_all_branches(user_id: int = Depends(get_current_user)):
    with Session(engine) as session:
        query = select(
            models.branch.id,
            models.branch.name,
        )
        branches = session.execute(query).mappings().all()

    if not branches:
        raise HTTPException(status_code=404, detail="no branches found")

    return branches


@router.get("/{branch_id}")
def get_single_branch(branch_id: int, user_id: int = Depends(get_current_user)):
    with Session(engine) as session:
        query = select(models.branch).where(models.branch.id == branch_id)
        branch = session.execute(query).mappings().all()

    if not branch:
        raise HTTPException(status_code=404, detail="branch not found")

    return branch
