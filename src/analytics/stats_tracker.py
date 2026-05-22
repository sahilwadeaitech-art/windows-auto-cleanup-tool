"""
Tracks cleanup stats over time for the analytics panel.
"""

from datetime import datetime, timedelta

from src.utils.config import get_cleanup_history, load_config
from src.utils.helpers import format_bytes


class StatsTracker:

    def get_recent_cleanups(self, days: int = 30) -> list:
        history = get_cleanup_history()
        cutoff = datetime.now() - timedelta(days=days)
        recent = []
        for entry in history:
            try:
                ts = datetime.fromisoformat(entry["timestamp"])
                if ts >= cutoff:
                    recent.append(entry)
            except (ValueError, KeyError):
                continue
        return recent

    def get_weekly_summary(self) -> dict:
        recent = self.get_recent_cleanups(days=7)
        total_bytes = sum(e.get("bytes_cleaned", 0) for e in recent)
        total_files = sum(e.get("files_removed", 0) for e in recent)
        return {
            "cleanups_count": len(recent),
            "total_bytes": total_bytes,
            "total_files": total_files,
            "bytes_display": format_bytes(total_bytes),
            "avg_per_cleanup": format_bytes(total_bytes // len(recent)) if recent else "0 B"
        }

    def get_monthly_summary(self) -> dict:
        recent = self.get_recent_cleanups(days=30)
        total_bytes = sum(e.get("bytes_cleaned", 0) for e in recent)
        total_files = sum(e.get("files_removed", 0) for e in recent)
        return {"cleanups_count": len(recent), "total_bytes": total_bytes, "total_files": total_files, "bytes_display": format_bytes(total_bytes)}

    def get_chart_data(self, days: int = 14) -> dict:
        """Prepare daily data points for charting (in MB)."""
        recent = self.get_recent_cleanups(days=days)
        daily = {}
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            daily[date] = {"bytes": 0, "files": 0, "count": 0}

        for entry in recent:
            try:
                date_key = datetime.fromisoformat(entry["timestamp"]).strftime("%Y-%m-%d")
                if date_key in daily:
                    daily[date_key]["bytes"] += entry.get("bytes_cleaned", 0)
                    daily[date_key]["files"] += entry.get("files_removed", 0)
                    daily[date_key]["count"] += 1
            except (ValueError, KeyError):
                continue

        sorted_dates = sorted(daily.keys())
        labels = [datetime.strptime(d, "%Y-%m-%d").strftime("%b %d") for d in sorted_dates]
        values = [daily[d]["bytes"] / (1024 * 1024) for d in sorted_dates]
        return {"labels": labels, "values": values, "unit": "MB"}

    def get_lifetime_stats(self) -> dict:
        config = load_config()
        return {
            "total_cleaned_bytes": config.get("total_cleaned_bytes", 0),
            "total_cleaned_display": format_bytes(config.get("total_cleaned_bytes", 0)),
            "cleanup_count": config.get("cleanup_count", 0),
            "last_cleanup": config.get("last_cleanup"),
            "first_use": config.get("first_use", None)
        }
