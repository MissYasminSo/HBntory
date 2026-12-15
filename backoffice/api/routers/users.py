from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from database import models
from database.database_engine import engine
from backoffice.api.schemas import userCreate, userUpdate
from backoffice.api.security import get_hashed_password, require_admin


router = APIRouter(
    prefix="/user",
    tags=["Users"]
)


@router.get("s")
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


@router.post("")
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


@router.put("/{user_id}")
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


@router.get("/{user_id}")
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


@router.delete("/{user_id}")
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

