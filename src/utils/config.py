"""
Configuration manager for SystemFlow.
Handles loading/saving user preferences and cleanup settings.
"""

import json
from pathlib import Path
from datetime import datetime

from .constants import ROOT_DIR


CONFIG_FILE = ROOT_DIR / "data" / "config.json"
STATS_FILE = ROOT_DIR / "data" / "cleanup_stats.json"


# Default configuration
DEFAULT_CONFIG = {
    "cleanup": {
        "windows_temp": True,
        "user_temp": True,
        "browser_cache": True,
        "recycle_bin": False,  # Disabled by default (medium risk)
        "prefetch": True
    },
    "preferences": {
        "confirm_before_cleanup": True,
        "generate_reports": True,
        "show_animations": True,
        "minimize_to_tray": False
    },
    "last_cleanup": None,
    "total_cleaned_bytes": 0,
    "cleanup_count": 0
}


def ensure_data_dir():
    """Create the data directory if it doesn't exist."""
    data_dir = ROOT_DIR / "data"
    data_dir.mkdir(exist_ok=True)


def load_config() -> dict:
    """Load configuration from disk, or return defaults."""
    ensure_data_dir()

    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r") as f:
                saved = json.load(f)
            # Merge with defaults to handle new keys in updates
            config = {**DEFAULT_CONFIG, **saved}
            return config
        except (json.JSONDecodeError, IOError):
            return DEFAULT_CONFIG.copy()

    return DEFAULT_CONFIG.copy()


def save_config(config: dict):
    """Persist configuration to disk."""
    ensure_data_dir()

    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2, default=str)
    except IOError as e:
        print(f"[Config] Failed to save: {e}")


def update_cleanup_stats(bytes_cleaned: int, files_removed: int):
    """Update cumulative cleanup statistics."""
    config = load_config()
    config["total_cleaned_bytes"] = config.get("total_cleaned_bytes", 0) + bytes_cleaned
    config["cleanup_count"] = config.get("cleanup_count", 0) + 1
    config["last_cleanup"] = datetime.now().isoformat()
    save_config(config)

    # Also update the detailed stats log
    _append_stats_entry(bytes_cleaned, files_removed)


def _append_stats_entry(bytes_cleaned: int, files_removed: int):
    """Append a cleanup entry to the stats history."""
    ensure_data_dir()

    history = []
    if STATS_FILE.exists():
        try:
            with open(STATS_FILE, "r") as f:
                history = json.load(f)
        except (json.JSONDecodeError, IOError):
            history = []

    entry = {
        "timestamp": datetime.now().isoformat(),
        "bytes_cleaned": bytes_cleaned,
        "files_removed": files_removed
    }
    history.append(entry)

    # Keep last 50 entries to avoid growing indefinitely
    history = history[-50:]

    try:
        with open(STATS_FILE, "w") as f:
            json.dump(history, f, indent=2)
    except IOError:
        pass


def get_cleanup_history() -> list:
    """Retrieve the cleanup stats history."""
    if STATS_FILE.exists():
        try:
            with open(STATS_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []
