"""
Windows Prefetch cleanup module.
Clears prefetch data that accumulates over time.
Requires administrator privileges for full access.
"""

from pathlib import Path
from typing import Callable

from src.utils.constants import PREFETCH_DIR
from src.utils.helpers import is_windows, is_admin


class PrefetchCleaner:
    """Manages scanning and cleaning of the Windows Prefetch folder."""

    def __init__(self):
        self.prefetch_path = PREFETCH_DIR

    def scan(self) -> dict:
        """Scan the prefetch directory for cleanable files."""
        results = {
            "total_size": 0,
            "file_count": 0,
            "requires_admin": True,
            "accessible": False
        }

        if not is_windows():
            return results

        if not self.prefetch_path.exists():
            return results

        try:
            for item in self.prefetch_path.iterdir():
                if item.is_file() and item.suffix.lower() in (".pf", ".db"):
                    try:
                        results["total_size"] += item.stat().st_size
                        results["file_count"] += 1
                    except (OSError, PermissionError):
                        continue

            results["accessible"] = True
        except PermissionError:
            # Need admin rights to read prefetch
            results["accessible"] = False
        except OSError:
            pass

        return results

    def clean(self, progress_callback: Callable = None) -> dict:
        """
        Remove prefetch files (.pf and .db).
        Best results when run as administrator.
        """
        results = {
            "files_removed": 0,
            "bytes_freed": 0,
            "errors": 0,
            "requires_admin": not is_admin()
        }

        if not is_windows() or not self.prefetch_path.exists():
            return results

        # Collect target files
        targets = []
        try:
            for item in self.prefetch_path.iterdir():
                if item.is_file() and item.suffix.lower() in (".pf", ".db"):
                    targets.append(item)
        except (PermissionError, OSError):
            results["errors"] += 1
            return results

        total = len(targets)

        for i, file_path in enumerate(targets):
            if progress_callback and total > 0:
                progress_callback(i + 1, total)

            try:
                size = file_path.stat().st_size
                file_path.unlink()
                results["files_removed"] += 1
                results["bytes_freed"] += size
            except PermissionError:
                results["errors"] += 1
            except OSError:
                results["errors"] += 1

        return results
