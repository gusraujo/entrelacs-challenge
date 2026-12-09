from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.config import get_settings
from app.security import create_access_token, hash_password, password_matches, user_id_from_token


def test_password_matches_only_the_original_password():
    password_hash = hash_password("correct horse")
    assert password_matches("correct horse", password_hash)
    assert not password_matches("wrong horse", password_hash)


def test_unknown_user_never_matches():
    assert not password_matches("anything", None)


def test_token_carries_the_user_id():
    assert user_id_from_token(create_access_token(42)) == 42


def _signed(claims: dict, secret: str | None = None) -> str:
    return jwt.encode(claims, secret or get_settings().jwt_secret, algorithm="HS256")


@pytest.mark.parametrize(
    "token",
    [
        "not-a-token",
        _signed({"sub": "42", "exp": datetime.now(UTC) + timedelta(hours=1)}, secret="a-different-secret-of-a-safe-length"),
        _signed({"sub": "42", "exp": datetime.now(UTC) - timedelta(seconds=1)}),
        _signed({"sub": "42"}),
        _signed({"sub": "not-a-number", "exp": datetime.now(UTC) + timedelta(hours=1)}),
    ],
    ids=["garbage", "foreign-signature", "expired", "no-expiry", "bad-subject"],
)
def test_invalid_tokens_give_no_user(token):
    assert user_id_from_token(token) is None
