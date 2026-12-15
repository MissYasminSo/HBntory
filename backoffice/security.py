import secrets
import hashlib
from pwdlib import PasswordHash
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.models import user_session, user
from database.database_engine import engine
from fastapi import HTTPException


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
