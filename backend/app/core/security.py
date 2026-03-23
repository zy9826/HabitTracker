from datetime import UTC, datetime, timedelta
import hashlib
import secrets
import warnings

from jose import jwt
from pwdlib import PasswordHash

from app.core.config import settings

password_hash = PasswordHash.recommended()
ALGORITHM = "HS256"
PERSONAL_ACCESS_TOKEN_PREFIX = "ht_pat_"
DEFAULT_JWT_SECRET = "replace-with-a-strong-secret"
LOCAL_LIKE_ENVS = {"local", "dev", "development", "test"}


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def ensure_safe_jwt_settings() -> None:
    current_env = settings.app_env.strip().lower()
    jwt_secret = settings.jwt_secret_key.strip()

    if jwt_secret == DEFAULT_JWT_SECRET:
        if current_env in LOCAL_LIKE_ENVS:
            warnings.warn(
                "Using the default JWT secret is only allowed for local/test development.",
                stacklevel=2,
            )
            return

        raise RuntimeError("JWT_SECRET_KEY must be replaced with a strong random value before startup.")

    if current_env not in LOCAL_LIKE_ENVS and len(jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET_KEY must be at least 32 characters long outside local/test environments.")


def create_access_token(subject: str) -> str:
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    payload = {
        "sub": subject,
        "kind": "access",
        "exp": expires_at,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[ALGORITHM])


def create_privacy_token(subject: str, token_version: int) -> str:
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    payload = {
        "sub": subject,
        "kind": "privacy",
        "privacy_token_version": token_version,
        "exp": expires_at,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=ALGORITHM)


def decode_privacy_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[ALGORITHM])


def create_personal_access_token() -> str:
    return f"{PERSONAL_ACCESS_TOKEN_PREFIX}{secrets.token_urlsafe(32)}"


def hash_personal_access_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_personal_access_token_prefix(token: str) -> str:
    return token[:20]
