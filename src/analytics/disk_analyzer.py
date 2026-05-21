"""
Disk usage analyzer.
Provides storage insights including per-drive breakdown and usage trends.
"""

import psutil
from typing import List

from src.utils.helpers import format_bytes, is_windows


class DiskAnalyzer:
    """Analyzes disk usage across all mounted drives."""

    def get_all_drives(self) -> List[dict]:
        """
        Get usage statistics for all available disk partitions.
        Returns a list of drive info dicts with usage percentages.
        """
        drives = []

        partitions = psutil.disk_partitions(all=False)

        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                drives.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "fstype": partition.fstype,
                    "total": usage.total,
                    "used": usage.used,
                    "free": usage.free,
                    "percent": usage.percent,
                    "total_display": format_bytes(usage.total),
                    "used_display": format_bytes(usage.used),
                    "free_display": format_bytes(usage.free)
                })
            except (PermissionError, OSError):
                # Some partitions may not be accessible
                continue

        return drives

    def get_primary_drive(self) -> dict:
        """Get usage info for the primary system drive (usually C:)."""
        drives = self.get_all_drives()

        # On Windows, look for C: drive
        for drive in drives:
            if is_windows() and "C:" in drive["device"]:
                return drive

        # Fallback to first available drive
        return drives[0] if drives else self._empty_drive()

    def get_storage_summary(self) -> dict:
        """
        Aggregate storage summary across all drives.
        Useful for the dashboard overview card.
        """
        drives = self.get_all_drives()

        total_space = sum(d["total"] for d in drives)
        total_used = sum(d["used"] for d in drives)
        total_free = sum(d["free"] for d in drives)

        return {
            "drives_count": len(drives),
            "total_space": total_space,
            "total_used": total_used,
            "total_free": total_free,
            "overall_percent": round((total_used / total_space * 100), 1) if total_space > 0 else 0,
            "total_display": format_bytes(total_space),
            "used_display": format_bytes(total_used),
            "free_display": format_bytes(total_free),
            "drives": drives
        }

    def get_health_score(self) -> dict:
        """
        Calculate a simple disk health score based on free space.
        Score ranges from 0-100, where 100 = plenty of free space.
        """
        primary = self.get_primary_drive()
        percent_used = primary.get("percent", 0)

        # Scoring logic:
        # < 50% used = excellent (90-100)
        # 50-70% used = good (70-89)
        # 70-85% used = fair (50-69)
        # 85-95% used = warning (25-49)
        # > 95% used = critical (0-24)

        if percent_used < 50:
            score = 90 + int((50 - percent_used) / 5)
            status = "excellent"
        elif percent_used < 70:
            score = 70 + int((70 - percent_used) / 2)
            status = "good"
        elif percent_used < 85:
            score = 50 + int((85 - percent_used) / 1.5)
            status = "fair"
        elif percent_used < 95:
            score = 25 + int((95 - percent_used) / 0.4)
            status = "warning"
        else:
            score = max(0, int((100 - percent_used) * 5))
            status = "critical"

        score = max(0, min(100, score))

        return {
            "score": score,
            "status": status,
            "percent_used": percent_used,
            "drive": primary.get("device", "Unknown")
        }

    def _empty_drive(self) -> dict:
        """Fallback for when no drives are accessible."""
        return {
            "device": "Unknown",
            "mountpoint": "/",
            "fstype": "unknown",
            "total": 0,
            "used": 0,
            "free": 0,
            "percent": 0,
            "total_display": "0 B",
            "used_display": "0 B",
            "free_display": "0 B"
        }
