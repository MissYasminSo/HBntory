from fastapi import APIRouter, HTTPException, Response, Depends, status
from sqlalchemy.orm import Session, query
from sqlalchemy import select, update
from datetime import datetime, timezone, timedelta

from database import models
from database.database_engine import engine
from backoffice.api.schemas import LoginRequest, AuthUserResponse
from backoffice.api.security import (
    verify_password,
    generate_session_token,
    hash_session_token,
    get_current_user
)


SESSION_VALIDITY_HOURS = 10


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/login")
def login(credentials: LoginRequest, response: Response) -> dict[str, str]:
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
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

        token = generate_session_token()
        token_hash = hash_session_token(token)

        new_session = models.user_session(
            user_id=account.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(
                hours=SESSION_VALIDITY_HOURS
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
        max_age=SESSION_VALIDITY_HOURS * 60 * 60
    )

    return {"message": "Login successful"}


@router.post("/logout-all")
def logout_all(response: Response, user_id: int = Depends(get_current_user)) -> dict[str, str]:
    with Session(engine) as session:
        query = (
            update(models.user_session)
            .where(
                models.user_session.user_id == user_id,
                models.user_session.revoked_at.is_(None)
            )
            .values(revoked_at=datetime.now(timezone.utc))
        )

        session.execute(query)
        session.commit()

    response.delete_cookie(
        key="session_token",
        httponly=True,
        secure=True,
        samesite="lax"
    )

    return {"message": "all sessions revoked"}


@router.get("/me")
def get_me(user_id: int = Depends(get_current_user)) -> AuthUserResponse:
    with Session(engine) as session:
        query = select(
            models.user.id,
            models.user.username,
            models.user.role_id,
            models.user.branch_id
        ).where(
            models.user.id == user_id,
            models.user.deleted_at.is_(None)
        )

        account = session.execute(query).mappings().one_or_none()

        if account is None:
            raise HTTPException(
                status_code=401,
                detail="User not found or inactive"
            )

        return AuthUserResponse(**account)
