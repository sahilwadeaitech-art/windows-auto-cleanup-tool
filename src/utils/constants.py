"""
Application-wide constants and theme configuration.
Centralizes all color values, sizing, and path definitions.
"""

import os
from pathlib import Path

# ─── Application Info ───────────────────────────────────────────────────────

APP_NAME = "SystemFlow"
APP_VERSION = "1.2.0"
APP_AUTHOR = "Sahil Wade"
APP_DESCRIPTION = "Windows Auto Cleanup & Optimization Tool"

# ─── Paths ──────────────────────────────────────────────────────────────────

ROOT_DIR = Path(__file__).parent.parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
REPORTS_DIR = ROOT_DIR / "reports"
DATA_DIR = ROOT_DIR / "data"

# Windows system paths (resolved at runtime)
WINDOWS_TEMP = Path(os.environ.get("TEMP", "C:/Windows/Temp"))
USER_TEMP = Path(os.environ.get("LOCALAPPDATA", "")) / "Temp"
PREFETCH_DIR = Path("C:/Windows/Prefetch")
RECYCLE_BIN = Path("C:/$Recycle.Bin")

# ─── Theme: SystemFlow ──────────────────────────────────────────────────────

class Theme:
    """SystemFlow dark theme palette."""

    # Core backgrounds
    BG_PRIMARY = "#0F172A"       # Slate Black - main background
    BG_SURFACE = "#1E293B"      # Graphite Gray - cards/panels
    BG_ELEVATED = "#334155"     # Slightly lighter for hover states

    # Accent colors
    ACCENT_PRIMARY = "#10B981"  # Emerald Green - main actions
    ACCENT_SECONDARY = "#22D3EE"  # Soft Cyan - secondary highlights
    ACCENT_HIGHLIGHT = "#84CC16"  # Lime - emphasis/badges

    # Status colors
    WARNING = "#F59E0B"         # Amber - warnings
    ERROR = "#EF4444"           # Soft Red - errors/critical
    SUCCESS = "#10B981"         # Same as primary for consistency

    # Text
    TEXT_PRIMARY = "#F8FAFC"    # Clean White
    TEXT_MUTED = "#94A3B8"      # Slate Gray
    TEXT_DISABLED = "#475569"   # Dark slate

    # Borders and dividers
    BORDER = "#334155"
    BORDER_LIGHT = "#475569"

    # Shadows (used as overlay colors for depth)
    SHADOW = "#0F172A"

# ─── UI Sizing ──────────────────────────────────────────────────────────────

class Sizing:
    """Standard sizing values for consistent layouts."""

    # Sidebar
    SIDEBAR_WIDTH = 220
    SIDEBAR_COLLAPSED = 60

    # Cards
    CARD_PADDING = 20
    CARD_RADIUS = 12
    CARD_MIN_HEIGHT = 120

    # Buttons
    BTN_HEIGHT = 38
    BTN_RADIUS = 8
    BTN_PADDING_X = 20

    # Spacing
    GAP_SM = 8
    GAP_MD = 16
    GAP_LG = 24
    GAP_XL = 32

    # Font sizes
    FONT_XS = 11
    FONT_SM = 12
    FONT_MD = 14
    FONT_LG = 16
    FONT_XL = 20
    FONT_XXL = 28
    FONT_DISPLAY = 36

# ─── Cleanup Categories ─────────────────────────────────────────────────────

CLEANUP_CATEGORIES = {
    "windows_temp": {
        "name": "Windows Temp Files",
        "description": "System temporary files",
        "icon": "🗑️",
        "risk": "low"
    },
    "user_temp": {
        "name": "User Temp Files",
        "description": "User-specific temporary data",
        "icon": "📁",
        "risk": "low"
    },
    "browser_cache": {
        "name": "Browser Cache",
        "description": "Cached web content from browsers",
        "icon": "🌐",
        "risk": "low"
    },
    "recycle_bin": {
        "name": "Recycle Bin",
        "description": "Deleted files waiting for permanent removal",
        "icon": "♻️",
        "risk": "medium"
    },
    "prefetch": {
        "name": "Prefetch Data",
        "description": "Windows prefetch cache files",
        "icon": "⚡",
        "risk": "low"
    }
}
