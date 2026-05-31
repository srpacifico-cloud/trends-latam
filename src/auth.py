import json
import os
import hashlib
import secrets
from pathlib import Path

_USERS_PATH = Path(__file__).resolve().parent.parent / "users.json"
_ADMIN_USER = "srpacifico"


def _load_users() -> dict:
    if not _USERS_PATH.exists():
        return {"users": {}}
    with open(_USERS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_users(data: dict):
    with open(_USERS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return f"{salt}${pwd_hash.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    salt, pwd_hash = stored.split("$", 1)
    computed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return computed.hex() == pwd_hash


def init_admin():
    admin_password = os.getenv("ADMIN_PASSWORD", "")
    admin_email = os.getenv("ADMIN_EMAIL", "srpacifico@gmail.com")

    data = _load_users()
    users = data["users"]

    if _ADMIN_USER not in users:
        users[_ADMIN_USER] = {
            "password": _hash_password(admin_password) if admin_password else "",
            "email": admin_email,
            "role": "admin",
            "approved": True,
        }
        _save_users(data)

    if admin_password:
        users[_ADMIN_USER]["password"] = _hash_password(admin_password)
        users[_ADMIN_USER]["email"] = admin_email
        users[_ADMIN_USER]["approved"] = True
        _save_users(data)


def authenticate(username: str, password: str) -> bool:
    data = _load_users()
    user = data["users"].get(username)
    if user is None:
        return False
    return _verify_password(password, user["password"])


def register_user(username: str, password: str, email: str) -> str:
    data = _load_users()
    users = data["users"]

    if username in users:
        return "Este usuário já existe."

    if len(username) < 3:
        return "Usuário deve ter no mínimo 3 caracteres."

    if len(password) < 4:
        return "Senha deve ter no mínimo 4 caracteres."

    users[username] = {
        "password": _hash_password(password),
        "email": email,
        "role": "user",
        "approved": False,
    }
    _save_users(data)
    return "ok"


def get_pending_users() -> list:
    data = _load_users()
    return [
        {"username": u, "email": info["email"]}
        for u, info in data["users"].items()
        if not info.get("approved") and info.get("role") != "admin"
    ]


def approve_user(username: str) -> bool:
    data = _load_users()
    if username not in data["users"]:
        return False
    data["users"][username]["approved"] = True
    _save_users(data)
    return True


def reject_user(username: str) -> bool:
    data = _load_users()
    if username not in data["users"]:
        return False
    del data["users"][username]
    _save_users(data)
    return True


def is_admin(username: str) -> bool:
    data = _load_users()
    user = data["users"].get(username)
    return user is not None and user.get("role") == "admin"


def is_approved(username: str) -> bool:
    data = _load_users()
    user = data["users"].get(username)
    if user is None:
        return False
    return user.get("approved", False)


def set_user_api_config(username: str, provider: str, api_key: str):
    data = _load_users()
    if username not in data["users"]:
        return
    data["users"][username]["api_config"] = {
        "provider": provider,
        "api_key": api_key,
    }
    _save_users(data)


def get_user_api_config(username: str) -> dict:
    data = _load_users()
    user = data["users"].get(username)
    if user is None:
        return {"provider": "google", "api_key": ""}
    cfg = user.get("api_config", {})
    return {
        "provider": cfg.get("provider", "google"),
        "api_key": cfg.get("api_key", ""),
    }
