"""
auth.py
-------
Authentication & role management for ArenaMind.

Uses PBKDF2-HMAC-SHA256 password hashing (stdlib `hashlib`, no external
dependency needed) with a per-user random salt. Roles: admin, organizer,
volunteer, fan.
"""

import binascii
import hashlib
import os
from datetime import datetime
from typing import Optional

from database import get_cursor
from utils.logger import get_logger

logger = get_logger("auth")

ROLES = ("admin", "organizer", "volunteer", "fan")
PBKDF2_ITERATIONS = 200_000


def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """Return (salt_hex, hash_hex) for a given plaintext password."""
    if salt is None:
        salt_bytes = os.urandom(16)
        salt = binascii.hexlify(salt_bytes).decode()
    else:
        salt_bytes = binascii.unhexlify(salt)

    pw_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt_bytes, PBKDF2_ITERATIONS
    )
    return salt, binascii.hexlify(pw_hash).decode()


def verify_password(password: str, salt: str, expected_hash: str) -> bool:
    _, computed = hash_password(password, salt)
    return computed == expected_hash


class AuthError(Exception):
    pass


def register_user(username: str, password: str, role: str, full_name: str = "",
                   language: str = "English") -> dict:
    username = username.strip().lower()
    if not username or not password:
        raise AuthError("Username and password are required.")
    if role not in ROLES:
        raise AuthError(f"Invalid role. Must be one of {ROLES}.")
    if len(password) < 6:
        raise AuthError("Password must be at least 6 characters.")

    with get_cursor() as cur:
        cur.execute("SELECT id FROM users WHERE username=?", (username,))
        if cur.fetchone():
            raise AuthError("Username already exists.")

    salt, pw_hash = hash_password(password)
    now = datetime.utcnow().isoformat()
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO users (username, password_hash, salt, role, full_name, language, created_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (username, pw_hash, salt, role, full_name, language, now),
        )
        user_id = cur.lastrowid

    logger.info("Registered new user '%s' with role '%s'.", username, role)
    return {"id": user_id, "username": username, "role": role, "full_name": full_name, "language": language}


def login_user(username: str, password: str) -> dict:
    username = username.strip().lower()
    with get_cursor() as cur:
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        row = cur.fetchone()

    if row is None:
        raise AuthError("Invalid username or password.")

    if not verify_password(password, row["salt"], row["password_hash"]):
        raise AuthError("Invalid username or password.")

    logger.info("User '%s' logged in.", username)
    return {
        "id": row["id"],
        "username": row["username"],
        "role": row["role"],
        "full_name": row["full_name"],
        "language": row["language"],
    }


def require_role(user: Optional[dict], allowed_roles: tuple) -> bool:
    """Return True if the given session user dict has one of the allowed roles."""
    return bool(user) and user.get("role") in allowed_roles
