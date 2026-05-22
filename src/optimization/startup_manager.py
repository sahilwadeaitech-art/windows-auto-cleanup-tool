"""
Startup app viewer — reads from registry keys and startup folders.
"""

import os
import subprocess
from pathlib import Path

from src.utils.helpers import is_windows


STARTUP_FOLDERS = {
    "user": Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs/Startup",
    "common": Path("C:/ProgramData/Microsoft/Windows/Start Menu/Programs/Startup")
}

STARTUP_REGISTRY_KEYS = [
    r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run",
    r"HKLM\Software\Microsoft\Windows\CurrentVersion\Run",
    r"HKCU\Software\Microsoft\Windows\CurrentVersion\RunOnce",
]


class StartupManager:

    def __init__(self):
        self._cached_items = None

    def get_startup_items(self, force_refresh: bool = False) -> list:
        if self._cached_items and not force_refresh:
            return self._cached_items
        if not is_windows():
            return self._get_sample_data()
        items = []
        items.extend(self._read_registry_entries())
        items.extend(self._read_folder_entries())
        self._cached_items = items
        return items

    def _read_registry_entries(self) -> list:
        entries = []
        for reg_key in STARTUP_REGISTRY_KEYS:
            try:
                result = subprocess.run(["reg", "query", reg_key], capture_output=True, text=True, timeout=10)
                if result.returncode != 0:
                    continue
                for line in result.stdout.splitlines():
                    line = line.strip()
                    if not line or line.startswith("HK") or line.startswith("---"):
                        continue
                    parts = line.split(None, 2)
                    if len(parts) >= 3 and "REG_" in parts[1]:
                        source = "Registry (User)" if "HKCU" in reg_key else "Registry (System)"
                        entries.append({"name": parts[0], "path": parts[2], "source": source, "enabled": True, "registry_key": reg_key})
            except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
                continue
        return entries

    def _read_folder_entries(self) -> list:
        entries = []
        for label, folder in STARTUP_FOLDERS.items():
            if not folder.exists():
                continue
            try:
                for item in folder.iterdir():
                    if item.is_file():
                        source = "Startup Folder (User)" if label == "user" else "Startup Folder (All Users)"
                        entries.append({"name": item.stem, "path": str(item), "source": source, "enabled": True, "is_shortcut": item.suffix.lower() == ".lnk"})
            except (OSError, PermissionError):
                continue
        return entries

    def get_startup_count(self) -> int:
        return len(self.get_startup_items())

    def get_startup_summary(self) -> dict:
        items = self.get_startup_items()
        summary = {"total": len(items), "registry_user": 0, "registry_system": 0, "folder": 0}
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
        """Fallback data when not running on Windows (for dev/testing)."""
        return [
            {"name": "OneDrive", "path": "C:\\Users\\User\\AppData\\Local\\Microsoft\\OneDrive\\OneDrive.exe", "source": "Registry (User)", "enabled": True},
            {"name": "Spotify", "path": "C:\\Users\\User\\AppData\\Roaming\\Spotify\\Spotify.exe", "source": "Registry (User)", "enabled": True},
            {"name": "Discord", "path": "C:\\Users\\User\\AppData\\Local\\Discord\\Update.exe --processStart Discord.exe", "source": "Registry (User)", "enabled": True},
            {"name": "SecurityHealth", "path": "C:\\Windows\\System32\\SecurityHealthSystray.exe", "source": "Registry (System)", "enabled": True},
            {"name": "RealTek Audio", "path": "C:\\Program Files\\Realtek\\Audio\\HDA\\RtkNGUI64.exe", "source": "Registry (System)", "enabled": True},
        ]
