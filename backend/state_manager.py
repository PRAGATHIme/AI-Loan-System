# backend/state_manager.py
#
# Single source of truth = data/applications.json
# Both customer_app and internal_app read/write this file directly.
# No in-memory caching — every call reads fresh from disk so both
# processes always see the latest data.

import json
from datetime import datetime
from pathlib import Path

APPLICATIONS_FILE = Path("data/applications.json")

# In-memory dict — kept for compatibility but always refreshed from file
APPLICATION_DB = {}


# ── HELPERS ───────────────────────────────────────────────────

def _load_from_file() -> dict:
    if not APPLICATIONS_FILE.exists():
        APPLICATIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
        return {}
    try:
        with open(APPLICATIONS_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except (json.JSONDecodeError, IOError):
        return {}


def _save_to_file(db: dict):
    APPLICATIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(APPLICATIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, default=str)


# ── PUBLIC API ────────────────────────────────────────────────

def save_application(app_id: str, result: dict):
    """Save a new application to JSON."""
    result["submitted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db = _load_from_file()
    db[app_id] = result
    _save_to_file(db)
    # Sync in-memory
    APPLICATION_DB[app_id] = result


def update_status(app_id: str, status: str, rejection_reason: str = "", decided_by: str = ""):
    """Update decision — writes to JSON immediately so customer sees it instantly."""
    db = _load_from_file()
    if app_id not in db:
        return
    db[app_id]["status"]     = status
    db[app_id]["decided_by"] = decided_by
    db[app_id]["decided_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if rejection_reason:
        db[app_id]["rejection_reason"] = rejection_reason
    else:
        db[app_id].pop("rejection_reason", None)
    _save_to_file(db)
    # Sync in-memory
    APPLICATION_DB.update(db)


def load_all_applications():
    """
    Load fresh data from JSON into APPLICATION_DB.
    Call this at the TOP of every Streamlit render cycle in the
    officer dashboard so it always reflects submitted applications.
    """
    global APPLICATION_DB
    fresh = _load_from_file()
    APPLICATION_DB.clear()
    APPLICATION_DB.update(fresh)
    return APPLICATION_DB


def get_all_applications() -> dict:
    """Always return fresh copy directly from JSON file."""
    return _load_from_file()


def get_application_status(app_id: str) -> dict:
    """
    Always reads from JSON directly — not from memory cache.
    Ensures customer sees officer decision in real time.
    """
    db    = _load_from_file()
    entry = db.get(app_id, {})
    return {
        "status":           entry.get("status",           "PENDING"),
        "rejection_reason": entry.get("rejection_reason", ""),
    }