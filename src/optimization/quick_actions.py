"""
Quick system actions module.
Provides one-click utility operations like DNS flush, cache clear, etc.
"""

import subprocess
from typing import Callable

from src.utils.helpers import is_windows, run_command, is_admin


class QuickActions:
    """
    Collection of quick system maintenance actions.
    Each action is a self-contained operation that can be triggered from the UI.
    """

    @staticmethod
    def get_available_actions() -> list:
        """Return all available quick actions with metadata."""
        actions = [
            {
                "id": "flush_dns",
                "name": "Flush DNS Cache",
                "description": "Clear the DNS resolver cache",
                "icon": "🌐",
                "requires_admin": False,
                "category": "network"
            },
            {
                "id": "clear_icon_cache",
                "name": "Clear Icon Cache",
                "description": "Reset Windows icon cache database",
                "icon": "🖼️",
                "requires_admin": False,
                "category": "system"
            },
            {
                "id": "restart_explorer",
                "name": "Restart Explorer",
                "description": "Restart Windows Explorer process",
                "icon": "📂",
                "requires_admin": False,
                "category": "system"
            },
            {
                "id": "open_task_manager",
                "name": "Open Task Manager",
                "description": "Launch Windows Task Manager",
                "icon": "📊",
                "requires_admin": False,
                "category": "tools"
            },
            {
                "id": "network_reset",
                "name": "Reset Network Stack",
                "description": "Reset Winsock and IP configuration",
                "icon": "📡",
                "requires_admin": True,
                "category": "network"
            },
            {
                "id": "clear_recent",
                "name": "Clear Recent Files",
                "description": "Remove recent files history from Explorer",
                "icon": "🕐",
                "requires_admin": False,
                "category": "privacy"
            },
            {
                "id": "clear_thumbnail_cache",
                "name": "Clear Thumbnail Cache",
                "description": "Remove cached thumbnail images",
                "icon": "🖼️",
                "requires_admin": False,
                "category": "system"
            },
            {
                "id": "open_disk_cleanup",
                "name": "Open Disk Cleanup",
                "description": "Launch Windows built-in Disk Cleanup utility",
                "icon": "💽",
                "requires_admin": False,
                "category": "tools"
            }
        ]
        return actions

    def execute(self, action_id: str) -> dict:
        """
        Execute a quick action by its ID.
        Returns a result dict with success status and message.
        """
        action_map = {
            "flush_dns": self._flush_dns,
            "clear_icon_cache": self._clear_icon_cache,
            "restart_explorer": self._restart_explorer,
            "open_task_manager": self._open_task_manager,
            "network_reset": self._network_reset,
            "clear_recent": self._clear_recent,
            "clear_thumbnail_cache": self._clear_thumbnail_cache,
            "open_disk_cleanup": self._open_disk_cleanup
        }

        handler = action_map.get(action_id)
        if not handler:
            return {"success": False, "message": f"Unknown action: {action_id}"}

        if not is_windows():
            return {"success": False, "message": "This action requires Windows"}

        return handler()

    def _flush_dns(self) -> dict:
        """Flush the DNS resolver cache."""
        success, output = run_command("ipconfig /flushdns")
        return {
            "success": success,
            "message": "DNS cache flushed successfully" if success else f"Failed: {output}"
        }

    def _clear_icon_cache(self) -> dict:
        """Delete the Windows icon cache files."""
        import os
        cache_path = os.path.join(os.environ.get("LOCALAPPDATA", ""), "IconCache.db")

        try:
            # Need to stop explorer first for icon cache
            if os.path.exists(cache_path):
                os.remove(cache_path)
            return {"success": True, "message": "Icon cache cleared. Restart Explorer to apply."}
        except (OSError, PermissionError) as e:
            return {"success": False, "message": f"Could not clear icon cache: {e}"}

    def _restart_explorer(self) -> dict:
        """Kill and restart the Windows Explorer process."""
        # Kill explorer
        success, _ = run_command("taskkill /f /im explorer.exe")
        if not success:
            return {"success": False, "message": "Failed to stop Explorer"}

        # Start it back up
        try:
            subprocess.Popen("explorer.exe", shell=True)
            return {"success": True, "message": "Explorer restarted successfully"}
        except OSError as e:
            return {"success": False, "message": f"Failed to restart Explorer: {e}"}

    def _open_task_manager(self) -> dict:
        """Launch Task Manager."""
        try:
            subprocess.Popen("taskmgr.exe", shell=True)
            return {"success": True, "message": "Task Manager opened"}
        except OSError as e:
            return {"success": False, "message": f"Failed to open Task Manager: {e}"}

    def _network_reset(self) -> dict:
        """Reset the network stack (requires admin)."""
        if not is_admin():
            return {"success": False, "message": "Requires administrator privileges"}

        commands = [
            "netsh winsock reset",
            "netsh int ip reset",
            "ipconfig /flushdns",
            "ipconfig /release",
            "ipconfig /renew"
        ]

        errors = []
        for cmd in commands:
            success, output = run_command(cmd)
            if not success:
                errors.append(f"{cmd}: {output}")

        if errors:
            return {"success": False, "message": f"Partial failure: {'; '.join(errors)}"}
        return {"success": True, "message": "Network stack reset. Restart recommended."}

    def _clear_recent(self) -> dict:
        """Clear the Recent files list in Windows Explorer."""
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
        """Remove Windows thumbnail cache files."""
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
        """Launch the built-in Windows Disk Cleanup utility."""
        try:
            subprocess.Popen("cleanmgr.exe", shell=True)
            return {"success": True, "message": "Disk Cleanup launched"}
        except OSError as e:
            return {"success": False, "message": f"Failed to launch: {e}"}


# Need Path import for _clear_recent and _clear_thumbnail_cache
from pathlib import Path
