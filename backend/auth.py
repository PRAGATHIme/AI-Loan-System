# backend/auth.py
#
# Stores officer credentials in data/officers.json
# Passwords are hashed with bcrypt — never stored in plain text.
#
# File structure:
# {
#   "username": {
#       "username":      "john",
#       "full_name":     "John Doe",
#       "email":         "john@bank.com",
#       "password_hash": "$2b$12$...",
#       "created_at":    "2024-01-01 10:00:00"
#   },
#   ...
# }

import json
import os
import bcrypt
from datetime import datetime
from pathlib import Path

OFFICERS_FILE = Path("data/officers.json")


# ── HELPERS ───────────────────────────────────────────────────

def _load_officers() -> dict:
    if not OFFICERS_FILE.exists():
        OFFICERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        return {}
    try:
        with open(OFFICERS_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def _save_officers(officers: dict):
    OFFICERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OFFICERS_FILE, "w") as f:
        json.dump(officers, f, indent=2, default=str)


def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ── REGISTER ─────────────────────────────────────────────────

def register_officer(username: str, email: str, password: str, full_name: str = "") -> dict:
    """
    Register a new loan officer.
    Returns {"success": True} or {"success": False, "error": "..."}
    """
    username = username.strip()
    email    = email.strip().lower()

    if not username or not email or not password:
        return {"success": False, "error": "All fields are required."}

    if len(password) < 6:
        return {"success": False, "error": "Password must be at least 6 characters."}

    officers = _load_officers()

    if username in officers:
        return {"success": False, "error": "Username already exists."}

    if any(o["email"] == email for o in officers.values()):
        return {"success": False, "error": "Email already registered."}

    officers[username] = {
        "username":      username,
        "full_name":     full_name.strip(),
        "email":         email,
        "password_hash": _hash_password(password),
        "created_at":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    _save_officers(officers)
    return {"success": True}


# ── LOGIN ────────────────────────────────────────────────────

def login_officer(username: str, password: str) -> dict:
    """
    Authenticate a loan officer.
    Returns {"success": True, "officer": {...}} or {"success": False, "error": "..."}
    """
    username = username.strip()
    officers = _load_officers()

    if username not in officers:
        return {"success": False, "error": "Username not found."}

    officer = officers[username]

    if not _verify_password(password, officer["password_hash"]):
        return {"success": False, "error": "Incorrect password."}

    # Return officer data without the password hash
    safe = {k: v for k, v in officer.items() if k != "password_hash"}
    return {"success": True, "officer": safe}