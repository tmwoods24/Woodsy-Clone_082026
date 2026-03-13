import hashlib
import secrets
from typing import Tuple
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


# ---------------------------------------------------------------------------
# Plan model-access rules (keyed by plan_id)
# ---------------------------------------------------------------------------

_PLAN_MODEL_TIERS: dict[str, set[str]] = {
    # Pony: Haiku only
    "plan_pony": {"haiku"},
    # Centaur: Haiku + Sonnet
    "plan_centaur": {"haiku", "sonnet"},
    # Unicorn: all models
    "plan_unicorn": {"haiku", "sonnet", "opus"},
}


def _model_family(model_id: str) -> str:
    """Return 'haiku', 'sonnet', or 'opus' from any Claude model ID string."""
    m = model_id.lower()
    if "haiku" in m:
        return "haiku"
    if "opus" in m:
        return "opus"
    # Default to sonnet for unknown / GPT / etc. so non-Claude models
    # are treated permissively (plan controls Claude models specifically).
    return "sonnet"


async def check_entitlement(
    user_email: str,
    action: str,
) -> Tuple[bool, str | None]:
    """
    Check whether *user_email* is allowed to perform *action*.

    action values
    -------------
    "memo_run"        — generate a memo (consumes one memo slot)
    "chat_query"      — send a chat message (consumes one credit)
    "model:{model_id}" — use a specific model (no side-effect)

    Returns
    -------
    (True, None)                  — allowed
    (False, "no_active_subscription")  — no paid plan
    (False, "memo_limit_reached")      — memo quota exhausted
    (False, "credit_limit_reached")    — credit quota exhausted
    (False, "model_not_allowed")       — model not on their plan
    """
    # Local imports to avoid circular dependency at module load time
    from web.database import (
        get_user_plan,
        get_user_usage,
        increment_memo_usage,
        increment_credit_usage,
    )

    plan = await get_user_plan(user_email)
    if not plan:
        return False, "no_active_subscription"

    usage = await get_user_usage(user_email)
    if not usage:
        return False, "no_active_subscription"

    plan_id = plan["id"]

    # ------------------------------------------------------------------
    # Model access check (no side-effects)
    # ------------------------------------------------------------------
    if action.startswith("model:"):
        model_id = action[len("model:"):]
        allowed_families = _PLAN_MODEL_TIERS.get(plan_id)
        if allowed_families is not None:
            family = _model_family(model_id)
            if family not in allowed_families:
                return False, "model_not_allowed"
        return True, None

    # ------------------------------------------------------------------
    # Memo run check
    # ------------------------------------------------------------------
    if action == "memo_run":
        memo_limit = plan["memo_limit"]
        memo_used = usage["memo_runs_used"]
        if memo_used >= memo_limit:
            return False, "memo_limit_reached"
        await increment_memo_usage(user_email)
        return True, None

    # ------------------------------------------------------------------
    # Chat credit check
    # Subscription credits are depleted first; rollover + top_up extend.
    # total_available = credit_limit + rollover_credits + top_up_credits
    #                   - chat_credits_used
    # ------------------------------------------------------------------
    if action == "chat_query":
        credit_limit = plan["credit_limit"]
        credits_used = usage["chat_credits_used"]
        rollover = usage.get("rollover_credits") or 0
        top_up = usage.get("top_up_credits") or 0
        total_available = credit_limit + rollover + top_up - credits_used
        if total_available <= 0:
            return False, "credit_limit_reached"
        await increment_credit_usage(user_email, 1)
        return True, None

    # Unknown action — allow by default
    return True, None
