from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.config import get_settings

TOKEN_ALGORITHM = "HS256"

# Checked when the email is unknown, so a wrong email takes as long as a wrong password.
_UNKNOWN_USER_HASH = bcrypt.hashpw(b"unknown-user", bcrypt.gensalt()).decode()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def password_matches(password: str, password_hash: str | None) -> bool:
    matches = bcrypt.checkpw(password.encode(), (password_hash or _UNKNOWN_USER_HASH).encode())
    return matches and password_hash is not None


def create_access_token(user_id: int) -> str:
    settings = get_settings()
    issued_at = datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "iat": issued_at,
        "exp": issued_at + timedelta(minutes=settings.token_lifetime_minutes),
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=TOKEN_ALGORITHM)


def user_id_from_token(token: str) -> int | None:
    """Returns None for any token that is malformed, expired or not signed by us."""
    try:
        claims = jwt.decode(
            token,
            get_settings().jwt_secret,
            algorithms=[TOKEN_ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        return int(claims["sub"])
    except (jwt.PyJWTError, ValueError):
        return None
