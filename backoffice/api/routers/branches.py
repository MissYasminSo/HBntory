from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from database import models
from database.database_engine import engine
from backoffice.api.schemas import BranchResponse
from backoffice.api.security import get_current_user


router = APIRouter(
    prefix="/branch",
    tags=["Branches"]
    )


@router.get("es")
def get_all_branches(user_id: int = Depends(get_current_user)) -> list[BranchResponse]:
    with Session(engine) as session:
        query = select(
            models.branch.id,
            models.branch.name,
        )
        branches = session.execute(query).mappings().all()

    if not branches:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="no branches found")

    return [BranchResponse(**branch) for branch in branches]


@router.get("/{branch_id}")
def get_single_branch(branch_id: int, user_id: int = Depends(get_current_user)) -> BranchResponse:
    with Session(engine) as session:
        query = select(
            models.branch.id,
            models.branch.name
        ).where(
            models.branch.id == branch_id
        )
        branch = session.execute(query).mappings().one_or_none()

    if not branch:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="branch not found")

    return BranchResponse(**branch)
