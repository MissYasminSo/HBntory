from fastapi import APIRouter, HTTPException, Response, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, update
from datetime import datetime, timezone, timedelta

from database import models
from database.database_engine import engine
from backoffice.api.schemas import LoginRequest
from backoffice.api.security import (
    verify_password,
    generate_session_token,
    hash_session_token,
    get_current_user
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login")
def login(credentials: LoginRequest, response: Response):
    with Session(engine) as session:
        query = select(models.user).where(
            models.user.username == credentials.username,
            models.user.deleted_at.is_(None)
        )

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
            expires_at=datetime.now(timezone.utc) + timedelta(
                hours=token_validity_hours
            )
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


@router.post("/logout-all")
def logout_all(
    response: Response,
    user_id: int = Depends(get_current_user)
):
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


@router.get("/me")
def get_me(user_id: int = Depends(get_current_user)):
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
