"""
Temporary file cleanup module.
Handles Windows system temp and user-specific temp directories.
"""

import os
import shutil
from pathlib import Path
from typing import Callable

from src.utils.constants import WINDOWS_TEMP, USER_TEMP
from src.utils.helpers import safe_delete, format_bytes


class TempCleaner:
    """Scans and removes temporary files from system and user temp folders."""

    def __init__(self):
        self.targets = {
            "windows_temp": WINDOWS_TEMP,
            "user_temp": USER_TEMP
        }

    def scan(self, category: str = "all") -> dict:
        """
        Scan temp directories and return size/file count info.
        Does NOT delete anything - just reports what can be cleaned.
        """
        results = {
            "total_size": 0,
            "file_count": 0,
            "directories": []
        }

        paths = self._get_target_paths(category)

        for label, path in paths.items():
            if not path.exists():
                continue

            dir_size = 0
            dir_files = 0

            try:
                for item in path.rglob("*"):
                    if item.is_file():
                        try:
                            dir_size += item.stat().st_size
                            dir_files += 1
                        except (OSError, PermissionError):
                            continue
            except (OSError, PermissionError):
                continue

            results["total_size"] += dir_size
            results["file_count"] += dir_files
            results["directories"].append({
                "name": label,
                "path": str(path),
                "size": dir_size,
                "files": dir_files
            })

        return results

    def clean(self, category: str = "all", progress_callback: Callable = None) -> dict:
        """
        Remove temporary files. Returns cleanup results.

        Args:
            category: 'windows_temp', 'user_temp', or 'all'
            progress_callback: Optional function(current, total) for UI updates
        """
        results = {
            "files_removed": 0,
            "bytes_freed": 0,
            "errors": 0,
            "skipped": 0
        }

        paths = self._get_target_paths(category)

        # First pass: count total for progress tracking
        total_items = 0
        for path in paths.values():
            if path.exists():
                try:
                    total_items += sum(1 for _ in path.rglob("*") if _.is_file())
                except (OSError, PermissionError):
                    pass

        current = 0

        for label, path in paths.items():
            if not path.exists():
                continue

            try:
                for item in path.rglob("*"):
                    if item.is_file():
                        current += 1
                        if progress_callback and total_items > 0:
                            progress_callback(current, total_items)

                        try:
                            file_size = item.stat().st_size
                            item.unlink()
                            results["files_removed"] += 1
                            results["bytes_freed"] += file_size
                        except (OSError, PermissionError):
                            # Some files are locked by active processes
                            results["skipped"] += 1
                        except Exception:
                            results["errors"] += 1

                # Try to remove empty subdirectories
                self._remove_empty_dirs(path)

            except (OSError, PermissionError):
                results["errors"] += 1

        return results

    def _get_target_paths(self, category: str) -> dict:
        """Get the relevant paths based on category filter."""
        if category == "all":
            return self.targets.copy()
        elif category in self.targets:
            return {category: self.targets[category]}
        return {}

    def _remove_empty_dirs(self, root: Path):
        """Clean up empty subdirectories after file removal."""
        try:
            for dirpath in sorted(root.rglob("*"), reverse=True):
                if dirpath.is_dir():
                    try:
                        # Only removes if empty
                        dirpath.rmdir()
                    except OSError:
                        pass
        except (OSError, PermissionError):
            pass
