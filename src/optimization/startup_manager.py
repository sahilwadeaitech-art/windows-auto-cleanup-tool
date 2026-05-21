"""
Startup application viewer and manager.
Reads Windows startup entries from registry and common startup folders.
"""

import os
import subprocess
from pathlib import Path
from typing import Callable

from src.utils.helpers import is_windows


# Common startup folder locations
STARTUP_FOLDERS = {
    "user": Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs/Startup",
    "common": Path("C:/ProgramData/Microsoft/Windows/Start Menu/Programs/Startup")
}

# Registry keys where startup items live
STARTUP_REGISTRY_KEYS = [
    r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run",
    r"HKLM\Software\Microsoft\Windows\CurrentVersion\Run",
    r"HKCU\Software\Microsoft\Windows\CurrentVersion\RunOnce",
]


class StartupManager:
    """
    Reads and displays startup applications.
    Provides visibility into what runs at boot time.
    """

    def __init__(self):
        self._cached_items = None

    def get_startup_items(self, force_refresh: bool = False) -> list:
        """
        Retrieve all startup entries from registry and startup folders.
        Returns a list of dicts with name, path, source, and status.
        """
        if self._cached_items and not force_refresh:
            return self._cached_items

        items = []

        if not is_windows():
            # Return sample data for development on non-Windows
            return self._get_sample_data()

        # Read from registry
        items.extend(self._read_registry_entries())

        # Read from startup folders
        items.extend(self._read_folder_entries())

        self._cached_items = items
        return items

    def _read_registry_entries(self) -> list:
        """Query registry startup keys using reg.exe."""
        entries = []

        for reg_key in STARTUP_REGISTRY_KEYS:
            try:
                result = subprocess.run(
                    ["reg", "query", reg_key],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                if result.returncode != 0:
                    continue

                # Parse reg query output
                for line in result.stdout.splitlines():
                    line = line.strip()
                    if not line or line.startswith("HK") or line.startswith("---"):
                        continue

                    # Registry entries format: "    name    REG_SZ    value"
                    parts = line.split(None, 2)
                    if len(parts) >= 3 and "REG_" in parts[1]:
                        name = parts[0]
                        path = parts[2] if len(parts) > 2 else "Unknown"

                        # Determine source label
                        source = "Registry (User)" if "HKCU" in reg_key else "Registry (System)"

                        entries.append({
                            "name": name,
                            "path": path,
                            "source": source,
                            "enabled": True,
                            "registry_key": reg_key
                        })

            except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
                continue

        return entries

    def _read_folder_entries(self) -> list:
        """Read startup shortcuts from filesystem startup folders."""
        entries = []

        for label, folder in STARTUP_FOLDERS.items():
            if not folder.exists():
                continue

            try:
                for item in folder.iterdir():
                    if item.is_file():
                        source = "Startup Folder (User)" if label == "user" else "Startup Folder (All Users)"
                        entries.append({
                            "name": item.stem,
                            "path": str(item),
                            "source": source,
                            "enabled": True,
                            "is_shortcut": item.suffix.lower() == ".lnk"
                        })
            except (OSError, PermissionError):
                continue

        return entries

    def get_startup_count(self) -> int:
        """Quick count of startup items without full details."""
        items = self.get_startup_items()
        return len(items)

    def get_startup_summary(self) -> dict:
        """Get a summary breakdown of startup items by source."""
        items = self.get_startup_items()

        summary = {
            "total": len(items),
            "registry_user": 0,
            "registry_system": 0,
            "folder": 0
        }

        for item in items:
            source = item.get("source", "")
            if "User" in source and "Registry" in source:
                summary["registry_user"] += 1
            elif "System" in source:
                summary["registry_system"] += 1
            else:
                summary["folder"] += 1

        return summary

    def _get_sample_data(self) -> list:
        """Sample data for development/testing on non-Windows systems."""
        return [
            {"name": "OneDrive", "path": "C:\\Users\\User\\AppData\\Local\\Microsoft\\OneDrive\\OneDrive.exe", "source": "Registry (User)", "enabled": True},
            {"name": "Spotify", "path": "C:\\Users\\User\\AppData\\Roaming\\Spotify\\Spotify.exe", "source": "Registry (User)", "enabled": True},
            {"name": "Discord", "path": "C:\\Users\\User\\AppData\\Local\\Discord\\Update.exe --processStart Discord.exe", "source": "Registry (User)", "enabled": True},
            {"name": "SecurityHealth", "path": "C:\\Windows\\System32\\SecurityHealthSystray.exe", "source": "Registry (System)", "enabled": True},
            {"name": "RealTek Audio", "path": "C:\\Program Files\\Realtek\\Audio\\HDA\\RtkNGUI64.exe", "source": "Registry (System)", "enabled": True},
        ]
