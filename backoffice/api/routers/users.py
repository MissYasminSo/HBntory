from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from sqlalchemy.sql.functions import now

from database import models
from database.database_engine import engine
from backoffice.api.schemas import UserCreate, UserResponse, UserUpdate
from backoffice.api.security import get_hashed_password, require_admin


router = APIRouter(
    prefix="/user",
    tags=["Users"]
)


@router.get("s")
async def get_all_users(user_id: int = Depends(require_admin)) -> list[UserResponse]:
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="no users found")

    return [UserResponse(**user) for user in users]


@router.post("")
async def create_user(user: UserCreate, user_id: int = Depends(require_admin)) -> UserResponse:
    with Session(engine) as session:
        branch = session.get(models.branch, user.branch_id)
        if not branch or branch.name == "admin":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="branch not found")

        role = session.get(models.role, user.role_id)
        if not role or role.name == "admin":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="role not found")

        query = select(models.user).where(models.user.username == user.username)

        existing_user = session.scalar(query)

        if existing_user :
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="username taken")

        new_user = models.user(
            username=user.username,
            password=get_hashed_password(user.password),
            role_id=role.id,
            branch_id=branch.id,
        )

        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        return UserResponse(
            id=new_user.id,
            username=new_user.username,
            role_id=new_user.role_id,
            branch_id=new_user.branch_id,
            created_at=new_user.created_at,
            last_updated=new_user.last_updated
        )


@router.put("/{user_id}")
def update_user(user_id: int, user_info: UserUpdate, admin_id: int = Depends(require_admin)) -> UserResponse:
    with Session(engine) as session:
        user = session.get(models.user, user_id)

        if not user or user.deleted_at:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")

        if user_info.username:
            if user_info.username != user.username:
                query = select(models.user).where(
                    models.user.username == user_info.username
                )

                existing_user = session.scalar(query)

                if existing_user :
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="username already taken")

            user.username = user_info.username

        if user_info.role_id:
            role = session.get(models.role, user_info.role_id)

            if not role or role.name == "admin" or user.role.name == "admin":
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="role not found")

            user.role_id = role.id

        if user_info.branch_id:
            branch = session.get(models.branch, user_info.branch_id)

            if not branch or branch.name == "admin":
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="branch not found")

            user.branch_id = branch.id

        if user_info.password:
            user.password = get_hashed_password(user_info.password)

        session.commit()
        session.refresh(user)

        return UserResponse(
            id=user.id,
            username=user.username,
            role_id=user.role_id,
            branch_id=user.branch_id,
            created_at=user.created_at,
            last_updated=user.last_updated
        )


@router.get("/{user_id}")
def get_single_user(user_id: int, admin_id: int = Depends(require_admin)) -> UserResponse:
    with Session(engine) as session:
        query = select(
            models.user.id,
            models.user.username,
            models.user.role_id,
            models.user.branch_id,
            models.user.created_at,
            models.user.last_updated
        ).where(
            models.user.id == user_id,
            models.user.deleted_at.is_(None)
        )

        user = session.execute(query).mappings().one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="user not found"
            )

        return UserResponse(**user)


@router.delete("/{user_id}")
def delete_user(user_id: int, admin_id: int = Depends(require_admin)) -> dict[str, str]:
    with Session(engine) as session:
        user = session.get(models.user, user_id)

        if (
            not user
            or user.deleted_at is not None
            or user.role.name == "admin"
        ):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")

        user.deleted_at = func.now()
        user.last_updated = func.now()

        session.commit()

        return {"message": "user deleted"}
