"""
Cleanup Manager - orchestrates all cleanup operations.
Provides a unified interface for scanning and cleaning across all modules.
"""

from typing import Callable
from datetime import datetime

from .temp_cleaner import TempCleaner
from .browser_cleaner import BrowserCleaner
from .recycle_bin import RecycleBinCleaner
from .prefetch_cleaner import PrefetchCleaner
from src.utils.config import update_cleanup_stats, load_config


class CleanupManager:
    """
    Central cleanup coordinator.
    Manages scan/clean operations and aggregates results from all cleaners.
    """

    def __init__(self):
        self.temp_cleaner = TempCleaner()
        self.browser_cleaner = BrowserCleaner()
        self.recycle_cleaner = RecycleBinCleaner()
        self.prefetch_cleaner = PrefetchCleaner()

        self._last_scan = None
        self._is_running = False

    @property
    def is_running(self) -> bool:
        return self._is_running

    def scan_all(self) -> dict:
        """
        Run a full system scan across all cleanup categories.
        Returns aggregated results with per-category breakdown.
        """
        results = {
            "total_size": 0,
            "total_files": 0,
            "categories": {},
            "scan_time": datetime.now().isoformat()
        }

        # Get user config to check which categories are enabled
        config = load_config()
        cleanup_settings = config.get("cleanup", {})

        # Scan temp files
        if cleanup_settings.get("windows_temp", True) or cleanup_settings.get("user_temp", True):
            temp_scan = self.temp_cleaner.scan()
            results["categories"]["temp"] = temp_scan
            results["total_size"] += temp_scan["total_size"]
            results["total_files"] += temp_scan["file_count"]

        # Scan browser cache
        if cleanup_settings.get("browser_cache", True):
            browser_scan = self.browser_cleaner.scan()
            results["categories"]["browser"] = browser_scan
            results["total_size"] += browser_scan["total_size"]
            results["total_files"] += browser_scan["file_count"]

        # Scan recycle bin
        if cleanup_settings.get("recycle_bin", False):
            recycle_scan = self.recycle_cleaner.scan()
            results["categories"]["recycle_bin"] = recycle_scan
            results["total_size"] += recycle_scan["total_size"]
            results["total_files"] += recycle_scan["file_count"]

        # Scan prefetch
        if cleanup_settings.get("prefetch", True):
            prefetch_scan = self.prefetch_cleaner.scan()
            results["categories"]["prefetch"] = prefetch_scan
            results["total_size"] += prefetch_scan["total_size"]
            results["total_files"] += prefetch_scan["file_count"]

        self._last_scan = results
        return results

    def run_cleanup(self, categories: list = None, progress_callback: Callable = None) -> dict:
        """
        Execute cleanup for specified categories (or all enabled ones).

        Args:
            categories: List of category keys, or None for all enabled
            progress_callback: function(category, current, total) for UI updates
        """
        if self._is_running:
            return {"error": "Cleanup already in progress"}

        self._is_running = True
        config = load_config()
        cleanup_settings = config.get("cleanup", {})

        results = {
            "total_freed": 0,
            "total_files": 0,
            "total_errors": 0,
            "categories": {},
            "timestamp": datetime.now().isoformat()
        }

        # Determine which categories to clean
        if categories is None:
            categories = [k for k, v in cleanup_settings.items() if v]

        total_categories = len(categories)

        try:
            for idx, category in enumerate(categories):
                cat_progress = None
                if progress_callback:
                    # Wrap progress to include category info
                    def make_callback(cat_name, cat_idx):
                        def cb(current, total):
                            progress_callback(cat_name, current, total, cat_idx, total_categories)
                        return cb
                    cat_progress = make_callback(category, idx)

                cat_results = self._clean_category(category, cat_progress)
                results["categories"][category] = cat_results
                results["total_freed"] += cat_results.get("bytes_freed", 0)
                results["total_files"] += cat_results.get("files_removed", 0)
                results["total_errors"] += cat_results.get("errors", 0)

        finally:
            self._is_running = False

        # Persist stats
        if results["total_freed"] > 0 or results["total_files"] > 0:
            update_cleanup_stats(results["total_freed"], results["total_files"])

        return results

    def _clean_category(self, category: str, progress_callback: Callable = None) -> dict:
        """Route cleanup to the appropriate cleaner module."""
        if category in ("windows_temp", "user_temp"):
            return self.temp_cleaner.clean(category=category, progress_callback=progress_callback)

        elif category == "browser_cache":
            return self.browser_cleaner.clean(progress_callback=progress_callback)

        elif category == "recycle_bin":
            result = self.recycle_cleaner.clean(progress_callback=progress_callback)
            return {
                "files_removed": result.get("files_removed", 0),
                "bytes_freed": result.get("bytes_freed", 0),
                "errors": 1 if result.get("error") else 0
            }

        elif category == "prefetch":
            return self.prefetch_cleaner.clean(progress_callback=progress_callback)

        return {"files_removed": 0, "bytes_freed": 0, "errors": 0}

    def get_last_scan(self) -> dict:
        """Return the most recent scan results, or None."""
        return self._last_scan

    def get_quick_summary(self) -> dict:
        """Get a quick summary for the dashboard without a full scan."""
        config = load_config()
        return {
            "last_cleanup": config.get("last_cleanup"),
            "total_cleaned": config.get("total_cleaned_bytes", 0),
            "cleanup_count": config.get("cleanup_count", 0)
        }
