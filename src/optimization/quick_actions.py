"""
Quick system actions — flush DNS, restart explorer, clear caches, etc.
"""

import subprocess
from pathlib import Path

from src.utils.helpers import is_windows, run_command, is_admin


class QuickActions:

    @staticmethod
    def get_available_actions() -> list:
        return [
            {"id": "flush_dns", "name": "Flush DNS Cache", "description": "Clear the DNS resolver cache", "icon": "\U0001f310", "requires_admin": False, "category": "network"},
            {"id": "clear_icon_cache", "name": "Clear Icon Cache", "description": "Reset Windows icon cache database", "icon": "\U0001f5bc\ufe0f", "requires_admin": False, "category": "system"},
            {"id": "restart_explorer", "name": "Restart Explorer", "description": "Restart Windows Explorer process", "icon": "\U0001f4c2", "requires_admin": False, "category": "system"},
            {"id": "open_task_manager", "name": "Open Task Manager", "description": "Launch Windows Task Manager", "icon": "\U0001f4ca", "requires_admin": False, "category": "tools"},
            {"id": "network_reset", "name": "Reset Network Stack", "description": "Reset Winsock and IP configuration", "icon": "\U0001f4e1", "requires_admin": True, "category": "network"},
            {"id": "clear_recent", "name": "Clear Recent Files", "description": "Remove recent files history from Explorer", "icon": "\U0001f550", "requires_admin": False, "category": "privacy"},
            {"id": "clear_thumbnail_cache", "name": "Clear Thumbnail Cache", "description": "Remove cached thumbnail images", "icon": "\U0001f5bc\ufe0f", "requires_admin": False, "category": "system"},
            {"id": "open_disk_cleanup", "name": "Open Disk Cleanup", "description": "Launch Windows built-in Disk Cleanup", "icon": "\U0001f4bd", "requires_admin": False, "category": "tools"}
        ]

    def execute(self, action_id: str) -> dict:
        action_map = {
            "flush_dns": self._flush_dns, "clear_icon_cache": self._clear_icon_cache,
            "restart_explorer": self._restart_explorer, "open_task_manager": self._open_task_manager,
            "network_reset": self._network_reset, "clear_recent": self._clear_recent,
            "clear_thumbnail_cache": self._clear_thumbnail_cache, "open_disk_cleanup": self._open_disk_cleanup
        }
        handler = action_map.get(action_id)
        if not handler:
            return {"success": False, "message": f"Unknown action: {action_id}"}
        if not is_windows():
            return {"success": False, "message": "This action requires Windows"}
        return handler()

    def _flush_dns(self) -> dict:
        success, output = run_command("ipconfig /flushdns")
        return {"success": success, "message": "DNS cache flushed successfully" if success else f"Failed: {output}"}

    def _clear_icon_cache(self) -> dict:
        import os
        cache_path = os.path.join(os.environ.get("LOCALAPPDATA", ""), "IconCache.db")
        try:
            if os.path.exists(cache_path):
                os.remove(cache_path)
            return {"success": True, "message": "Icon cache cleared. Restart Explorer to apply."}
        except (OSError, PermissionError) as e:
            return {"success": False, "message": f"Could not clear icon cache: {e}"}

    def _restart_explorer(self) -> dict:
        success, _ = run_command("taskkill /f /im explorer.exe")
        if not success:
            return {"success": False, "message": "Failed to stop Explorer"}
        try:
            subprocess.Popen("explorer.exe", shell=True)
            return {"success": True, "message": "Explorer restarted successfully"}
        except OSError as e:
            return {"success": False, "message": f"Failed to restart Explorer: {e}"}

    def _open_task_manager(self) -> dict:
        try:
            subprocess.Popen("taskmgr.exe", shell=True)
            return {"success": True, "message": "Task Manager opened"}
        except OSError as e:
            return {"success": False, "message": f"Failed: {e}"}

    def _network_reset(self) -> dict:
        if not is_admin():
            return {"success": False, "message": "Requires administrator privileges"}
        commands = ["netsh winsock reset", "netsh int ip reset", "ipconfig /flushdns", "ipconfig /release", "ipconfig /renew"]
        errors = []
        for cmd in commands:
            success, output = run_command(cmd)
            if not success:
                errors.append(f"{cmd}: {output}")
        if errors:
            return {"success": False, "message": f"Partial failure: {'; '.join(errors)}"}
        return {"success": True, "message": "Network stack reset. Restart recommended."}

    def _clear_recent(self) -> dict:
        import os
        recent_path = os.path.join(os.environ.get("APPDATA", ""), "Microsoft/Windows/Recent")
        removed = 0
        try:
            for item in Path(recent_path).iterdir():
                if item.is_file() and item.suffix.lower() == ".lnk":
                    try:
                        item.unlink()
                        removed += 1
                    except (OSError, PermissionError):
                        pass
            return {"success": True, "message": f"Cleared {removed} recent file entries"}
        except (OSError, PermissionError) as e:
            return {"success": False, "message": f"Error: {e}"}

    def _clear_thumbnail_cache(self) -> dict:
        import os
        cache_dir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft/Windows/Explorer")
        removed = 0
        try:
            for item in Path(cache_dir).iterdir():
                if item.is_file() and "thumbcache" in item.name.lower():
                    try:
                        item.unlink()
                        removed += 1
                    except (OSError, PermissionError):
                        pass
            return {"success": True, "message": f"Removed {removed} thumbnail cache files"}
        except (OSError, PermissionError) as e:
            return {"success": False, "message": f"Error: {e}"}

    def _open_disk_cleanup(self) -> dict:
        try:
            subprocess.Popen("cleanmgr.exe", shell=True)
            return {"success": True, "message": "Disk Cleanup launched"}
        except OSError as e:
            return {"success": False, "message": f"Failed: {e}"}
