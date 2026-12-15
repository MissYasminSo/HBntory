from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from database import models
from database.database_engine import engine
from backoffice.api.security import require_admin


router = APIRouter(
    prefix="/role",
    tags=["Roles"]
)


@router.get("s")
def get_all_roles(admin_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query = select(
            models.role.id,
            models.role.name,
        )
        roles = session.execute(query).mappings().all()

    if not roles:
        raise HTTPException(status_code=404, detail="no roles found")

    return roles


@router.get("/{role_id}")
def get_single_role(role_id: int, admin_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query = select(models.role).where(models.role.id == role_id)
        role = session.execute(query).mappings().all()

    if not role:
        raise HTTPException(status_code=404, detail="role not found")

    return role
