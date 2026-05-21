"""
General-purpose helper functions used across the application.
Formatting, file operations, system checks, etc.
"""

import os
import platform
import subprocess
from pathlib import Path
from datetime import datetime


def format_bytes(size_bytes: int) -> str:
    """Convert bytes to a human-readable string (KB, MB, GB)."""
    if size_bytes < 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]
    index = 0

    size = float(size_bytes)
    while size >= 1024 and index < len(units) - 1:
        size /= 1024
        index += 1

    if index == 0:
        return f"{int(size)} B"
    return f"{size:.1f} {units[index]}"


def format_number(num: int) -> str:
    """Format a number with comma separators (e.g., 1,234,567)."""
    return f"{num:,}"


def format_timestamp(iso_string: str) -> str:
    """Convert ISO timestamp to a friendly display string."""
    try:
        dt = datetime.fromisoformat(iso_string)
        now = datetime.now()
        diff = now - dt

        if diff.days == 0:
            hours = diff.seconds // 3600
            if hours == 0:
                minutes = diff.seconds // 60
                return f"{minutes} min ago" if minutes > 1 else "Just now"
            return f"{hours}h ago"
        elif diff.days == 1:
            return "Yesterday"
        elif diff.days < 7:
            return f"{diff.days} days ago"
        else:
            return dt.strftime("%b %d, %Y")
    except (ValueError, TypeError):
        return "Never"


def get_directory_size(path: Path) -> int:
    """Calculate total size of a directory recursively."""
    total = 0
    try:
        for entry in path.rglob("*"):
            if entry.is_file():
                try:
                    total += entry.stat().st_size
                except (OSError, PermissionError):
                    continue
    except (OSError, PermissionError):
        pass
    return total


def count_files(path: Path) -> int:
    """Count files in a directory (non-recursive for performance)."""
    count = 0
    try:
        for entry in path.iterdir():
            if entry.is_file():
                count += 1
    except (OSError, PermissionError):
        pass
    return count


def is_windows() -> bool:
    """Check if running on Windows."""
    return platform.system() == "Windows"


def is_admin() -> bool:
    """Check if the application has administrator privileges."""
    if not is_windows():
        return False
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except (AttributeError, OSError):
        return False


def run_command(command: str, shell: bool = True) -> tuple:
    """
    Run a system command and return (success, output).
    Used for quick actions like flushing DNS, restarting Explorer, etc.
    """
    try:
        result = subprocess.run(
            command,
            shell=shell,
            capture_output=True,
            text=True,
            timeout=30
        )
        success = result.returncode == 0
        output = result.stdout.strip() or result.stderr.strip()
        return success, output
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, str(e)


def safe_delete(path: Path) -> bool:
    """Safely attempt to delete a file, returning success status."""
    try:
        if path.is_file():
            path.unlink()
            return True
    except (OSError, PermissionError):
        pass
    return False


def get_windows_version() -> str:
    """Get a friendly Windows version string."""
    if not is_windows():
        return "Non-Windows OS"

    version = platform.version()
    release = platform.release()

    # Map build numbers to friendly names
    build = int(version.split(".")[2]) if version.count(".") >= 2 else 0
    if build >= 22000:
        return "Windows 11"
    elif release == "10":
        return "Windows 10"
    elif release == "8":
        return "Windows 8.1"
    elif release == "7":
        return "Windows 7"
    else:
        return f"Windows {release}"
