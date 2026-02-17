import hashlib
import secrets
from fastapi import Request, HTTPException
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from web.config import APP_SECRET_KEY, SESSION_MAX_AGE

serializer = URLSafeTimedSerializer(APP_SECRET_KEY)


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return f"{salt}:{hashed.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    salt, stored_hash = password_hash.split(":")
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return hashed.hex() == stored_hash


def create_session_token(email: str) -> str:
    return serializer.dumps({"email": email})


def verify_session_token(token: str) -> dict | None:
    try:
        data = serializer.loads(token, max_age=SESSION_MAX_AGE)
        if "email" in data:
            return data
        return None
    except (BadSignature, SignatureExpired):
        return None


def get_current_user_email(request: Request) -> str | None:
    token = request.cookies.get("session")
    if not token:
        return None
    data = verify_session_token(token)
    return data["email"] if data else None


def is_authenticated(request: Request) -> bool:
    return get_current_user_email(request) is not None
