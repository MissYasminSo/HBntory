import secrets
import hashlib
from pwdlib import PasswordHash
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.models import user_session, user
from database.database_engine import engine
from fastapi import HTTPException, Cookie, Depends, status
from enum import IntEnum


ADMIN_ROLE_ID = 1
COMMON_USER_ROLE_ID = 2


password_hash = PasswordHash.recommended()


def get_hashed_password(plain_password: str) -> str:
    return password_hash.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def generate_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def validate_session(token: str) -> int:
    token_hash = hash_session_token(token)
    with Session(engine) as session:
        query = (
            select(user_session.user_id)
            .join(user_session.user)
            .where(
                user_session.token_hash == token_hash,
                user_session.expires_at > datetime.now(timezone.utc),
                user_session.revoked_at.is_(None),
                user.deleted_at.is_(None)
            )
        )

        user_id = session.scalar(query)

        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or expired session")

        return user_id


def get_current_user(session_token: str | None = Cookie(default=None, include_in_schema=False)) -> int:
    if not session_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="not authenticated")

    return validate_session(session_token)


def require_admin(user_id: int = Depends(get_current_user)) -> int:
    with Session(engine) as session:
        account = session.get(user, user_id)

        if account is None or account.deleted_at is not None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid user")

        if account.role_id != ADMIN_ROLE_ID:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="admin access required")

        return account.id


def require_common_user(user_id: int = Depends(get_current_user)) -> int:
    with Session(engine) as session:
        account = session.get(user, user_id)

        if account is None or account.deleted_at is not None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid user")

        if account.role_id != COMMON_USER_ROLE_ID:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="common user access required")

        return account.id
