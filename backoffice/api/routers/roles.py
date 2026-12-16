from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from database import models
from database.database_engine import engine
from backoffice.api.schemas import RoleResponse
from backoffice.api.security import require_admin


router = APIRouter(
    prefix="/role",
    tags=["Roles"]
)


@router.get("s")
def get_all_roles(admin_id: int = Depends(require_admin)) -> list[RoleResponse]:
    with Session(engine) as session:
        query = select(
            models.role.id,
            models.role.name,
        )
        roles = session.execute(query).mappings().all()

    if not roles:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="no roles found")

    return [RoleResponse(**role) for role in roles]

@router.get("/{role_id}")
def get_single_role(role_id: int, admin_id: int = Depends(require_admin)):
    with Session(engine) as session:
        query = select(
            models.role.id,
            models.role.name
        ).where(
            models.role.id == role_id
        )

        role = session.execute(query).mappings().one_or_none()

    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="role not found")

    return RoleResponse(**role)
