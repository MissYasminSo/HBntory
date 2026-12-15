import secrets
import hashlib
from pwdlib import PasswordHash
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.models import user_session, user
from database.database_engine import engine
from fastapi import HTTPException, Cookie, Depends
from enum import IntEnum


password_hash = PasswordHash.recommended()


def get_hashed_password(plain_password):
    return password_hash.hash(plain_password)


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def generate_session_token():
    return secrets.token_urlsafe(32)


def hash_session_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def validate_session(token):
    token_hash = hash_session_token(token)
    with Session(engine) as session:
        auth_session = session.scalar(
            select(user_session)
            .join(user_session.user)
            .where(
                user_session.token_hash == token_hash,
                user_session.expires_at > datetime.now(timezone.utc),
                user_session.revoked_at.is_(None),
                user.deleted_at.is_(None)
            )
        )
        if auth_session is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired session"
            )
        return auth_session.user_id

def get_current_user(session_token: str | None = Cookie(default=None, include_in_schema=False)) -> int:
    if session_token is None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    return validate_session(session_token)


def require_admin(user_id: int = Depends(get_current_user)) -> int:
    with Session(engine) as session:
        account = session.get(user, user_id)

        if account is None or account.deleted_at is not None:
            raise HTTPException(
                status_code=401,
                detail="Invalid user"
            )

        if account.role_id != 1:
            raise HTTPException(
                status_code=403,
                detail="Admin access required"
            )

        return account.id


def require_common_user(user_id: int = Depends(get_current_user)) -> int:
    with Session(engine) as session:
        account = session.get(user, user_id)

        if account is None or account.deleted_at is not None:
            raise HTTPException(
                status_code=401,
                detail="Invalid user"
            )

        if account.role_id != 2:
            raise HTTPException(
                status_code=403,
                detail="Common user access required"
            )

        return account.id
