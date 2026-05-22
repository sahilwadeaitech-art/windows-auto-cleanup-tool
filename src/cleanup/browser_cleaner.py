"""
Browser cache cleanup — supports Chrome, Edge, Firefox, and Brave.
Detects which browsers are installed by checking if their cache dirs exist.
"""

import os
import shutil
from pathlib import Path
from typing import Callable


# Standard cache locations for popular browsers (Windows)
BROWSER_CACHE_PATHS = {
    "chrome": {
        "name": "Google Chrome",
        "cache": Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/User Data/Default/Cache",
        "code_cache": Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/User Data/Default/Code Cache",
    },
    "edge": {
        "name": "Microsoft Edge",
        "cache": Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Edge/User Data/Default/Cache",
        "code_cache": Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Edge/User Data/Default/Code Cache",
    },
    "firefox": {
        "name": "Mozilla Firefox",
        "cache": Path(os.environ.get("LOCALAPPDATA", "")) / "Mozilla/Firefox/Profiles",
    },
    "brave": {
        "name": "Brave Browser",
        "cache": Path(os.environ.get("LOCALAPPDATA", "")) / "BraveSoftware/Brave-Browser/User Data/Default/Cache",
    }
}


class BrowserCleaner:
    """Identifies and cleans browser cache data across installed browsers."""

    def __init__(self):
        self.detected_browsers = self._detect_installed()

    def _detect_installed(self) -> dict:
        """Check which browsers have cache directories present."""
        installed = {}
        for key, info in BROWSER_CACHE_PATHS.items():
            paths_to_check = [v for k, v in info.items() if k != "name" and isinstance(v, Path)]
            if any(p.exists() for p in paths_to_check):
                installed[key] = info
        return installed

    def scan(self) -> dict:
        """
        Scan all detected browser caches.
        Returns total reclaimable space and per-browser breakdown.
        """
        results = {
            "total_size": 0,
            "file_count": 0,
            "browsers": []
        }

        for key, info in self.detected_browsers.items():
            browser_size = 0
            browser_files = 0

            cache_dirs = [v for k, v in info.items() if k != "name" and isinstance(v, Path)]

            for cache_path in cache_dirs:
                if not cache_path.exists():
                    continue

                try:
                    for item in cache_path.rglob("*"):
                        if item.is_file():
                            try:
                                browser_size += item.stat().st_size
                                browser_files += 1
                            except (OSError, PermissionError):
                                continue
                except (OSError, PermissionError):
                    continue

            if browser_files > 0:
                results["total_size"] += browser_size
                results["file_count"] += browser_files
                results["browsers"].append({
                    "key": key,
                    "name": info["name"],
                    "size": browser_size,
                    "files": browser_files
                })

        return results

    def clean(self, browsers: list = None, progress_callback: Callable = None) -> dict:
        """
        Clear cache for specified browsers (or all detected ones).

        Args:
            browsers: List of browser keys to clean, or None for all
            progress_callback: Optional function(current, total) for progress
        """
        results = {
            "files_removed": 0,
            "bytes_freed": 0,
            "errors": 0,
            "browsers_cleaned": []
        }

        targets = self.detected_browsers
        if browsers:
            targets = {k: v for k, v in targets.items() if k in browsers}

        # Count total files for progress
        total_files = 0
        for info in targets.values():
            cache_dirs = [v for k, v in info.items() if k != "name" and isinstance(v, Path)]
            for cache_path in cache_dirs:
                if cache_path.exists():
                    try:
                        total_files += sum(1 for f in cache_path.rglob("*") if f.is_file())
                    except (OSError, PermissionError):
                        pass

        current = 0

        for key, info in targets.items():
            browser_freed = 0
            cache_dirs = [v for k, v in info.items() if k != "name" and isinstance(v, Path)]

            for cache_path in cache_dirs:
                if not cache_path.exists():
                    continue

                try:
                    for item in cache_path.rglob("*"):
                        if item.is_file():
                            current += 1
                            if progress_callback and total_files > 0:
                                progress_callback(current, total_files)

                            try:
                                size = item.stat().st_size
                                item.unlink()
                                results["files_removed"] += 1
                                results["bytes_freed"] += size
                                browser_freed += size
                            except (OSError, PermissionError):
                                results["errors"] += 1
                except (OSError, PermissionError):
                    results["errors"] += 1

            if browser_freed > 0:
                results["browsers_cleaned"].append(info["name"])

        return results

    def get_browser_list(self) -> list:
        """Return list of detected browsers with their display names."""
        return [
            {"key": k, "name": v["name"]}
            for k, v in self.detected_browsers.items()
        ]
