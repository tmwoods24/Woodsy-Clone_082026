import hashlib
import math
import secrets
from typing import Tuple
from fastapi import Request, HTTPException
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from web.config import APP_SECRET_KEY, SESSION_MAX_AGE

serializer = URLSafeTimedSerializer(APP_SECRET_KEY)


# ---------------------------------------------------------------------------
# Credit pricing
# ---------------------------------------------------------------------------

_MODEL_PRICING: dict[str, dict[str, float]] = {
    "claude-haiku-4-5-20251001":  {"input": 1.00,  "output": 5.00},
    "claude-haiku-4-5":           {"input": 1.00,  "output": 5.00},
    "claude-sonnet-5":            {"input": 3.00,  "output": 15.00},
    "claude-opus-5":              {"input": 5.00,  "output": 25.00},
    "gpt-5.6-sol":                {"input": 5.00,  "output": 30.00},
    "gpt-5.6":                    {"input": 5.00,  "output": 30.00},
    "gpt-5.6-luna":               {"input": 1.00,  "output": 6.00},
}
_DEFAULT_PRICING = {"input": 3.00, "output": 15.00}  # fallback: Sonnet pricing
_CREDITS_PER_USD = 50  # 1 credit = $0.02


def calculate_credits(model: str, input_tokens: int, output_tokens: int) -> int:
    """Return the number of credits to deduct for an API call (minimum 1)."""
    p = _MODEL_PRICING.get(model, _DEFAULT_PRICING)
    api_cost = (
        (input_tokens  / 1_000_000) * p["input"] +
        (output_tokens / 1_000_000) * p["output"]
    )
    return max(1, math.ceil(api_cost * _CREDITS_PER_USD))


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


# ---------------------------------------------------------------------------
# Plan model-access rules (keyed by plan_id)
# ---------------------------------------------------------------------------

_PLAN_ALLOWED_MODELS: dict[str, list[str]] = {
    "plan_pony": [
        "claude-haiku-4-5-20251001",
        "claude-haiku-4-5",
        "gpt-5.6-luna",
    ],
    "plan_centaur": [
        "claude-haiku-4-5-20251001",
        "claude-haiku-4-5",
        "claude-sonnet-5",
        "gpt-5.6-sol",
        "gpt-5.6",
        "gpt-5.6-luna",
    ],
    # plan_unicorn: no restriction (None = all allowed, incl. claude-opus-5)
}


async def check_entitlement(
    user_email: str,
    action: str,
) -> Tuple[bool, str | None, dict | None]:
    """
    Check whether *user_email* is allowed to perform *action*.

    action values
    -------------
    "memo_run"         — generate a memo (consumes one memo slot)
    "chat_query"       — send a chat message (consumes one credit)
    "model:{model_id}" — use a specific model (no side-effect)

    Returns
    -------
    (True, None)
    (False, "no_active_subscription")
    (False, "memo_limit_reached")
    (False, "credit_limit_reached")
    (False, "model_not_allowed")
    (False, "demo_exhausted")
    """
    from web.database import (
        get_user,
        get_user_plan,
        get_user_usage,
        increment_memo_usage,
        increment_credit_usage,
        get_demo_usage,
        increment_usage_field,
    )

    user = await get_user(user_email)
    if user and user.get("access_tier") == "owner":
        return True, None, None

    is_demo = user and user.get("access_tier") == "demo"

    # ------------------------------------------------------------------
    # Demo path — fixed allowance, no plan or billing period required
    # ------------------------------------------------------------------
    if is_demo:
        usage = await get_demo_usage(user_email)
        if not usage:
            return False, "demo_exhausted"

        memo_limit = usage.get("memo_limit") or 1
        credit_limit = usage.get("credit_limit") or 20

        # Demo users can use any model
        if action.startswith("model:"):
            return True, None, None

        if action == "memo_run":
            if usage["memo_runs_used"] >= memo_limit:
                return False, "demo_exhausted", None
            await increment_usage_field(usage["id"], "memo_runs_used")
            return True, None, None

        if action == "chat_query":
            if credit_limit - usage["chat_credits_used"] <= 0:
                return False, "demo_exhausted", None
            return True, None, None  # actual deduction happens after API call

        return True, None, None

    # ------------------------------------------------------------------
    # Paid plan path
    # ------------------------------------------------------------------
    plan = await get_user_plan(user_email)
    if not plan:
        return False, "no_active_subscription", None

    usage = await get_user_usage(user_email)
    if not usage:
        return False, "no_active_subscription", None

    plan_id = plan["id"]

    if action.startswith("model:"):
        model_id = action[len("model:"):]
        allowed = _PLAN_ALLOWED_MODELS.get(plan_id)  # None = no restriction (Unicorn)
        if allowed is not None and model_id not in allowed:
            return False, "model_not_allowed", {"allowed_models": allowed}
        return True, None, None

    if action == "memo_run":
        if usage["memo_runs_used"] >= plan["memo_limit"]:
            return False, "memo_limit_reached", None
        await increment_memo_usage(user_email)
        return True, None, None

    if action == "chat_query":
        credit_limit = plan["credit_limit"]
        credits_used = usage["chat_credits_used"]
        rollover = usage.get("rollover_credits") or 0
        top_up_expiry = usage.get("top_up_expiry") or None
        from datetime import date as _date
        top_up_expired = bool(top_up_expiry and _date.today().isoformat() > top_up_expiry)
        top_up = 0 if top_up_expired else (usage.get("top_up_credits") or 0)
        if credit_limit + rollover + top_up - credits_used <= 0:
            return False, "credit_limit_reached", None
        return True, None, None  # actual deduction happens after API call

    return True, None, None


# ---------------------------------------------------------------------------
# Resource ownership enforcement
# ---------------------------------------------------------------------------

async def check_resource_ownership(resource_user_email: str | None, request_user_email: str) -> None:
    """
    Raise HTTP 403 if *request_user_email* does not own the resource.

    Legacy resources with no owner (resource_user_email is None) are accessible
    to any authenticated user for backwards compatibility.
    Owner-tier accounts bypass the check.
    """
    from fastapi import HTTPException as _HTTPException
    if resource_user_email is None:
        return  # pre-isolation resource — allow
    if resource_user_email == request_user_email:
        return  # owner match
    # Owner-tier bypass (async import avoids circular dependency)
    from web.database import get_user as _get_user
    user = await _get_user(request_user_email)
    if user and user.get("access_tier") == "owner":
        return
    raise _HTTPException(status_code=403, detail="Access denied")
