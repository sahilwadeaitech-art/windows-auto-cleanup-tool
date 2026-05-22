"""
Disk usage analysis — per-drive stats and health scoring.
"""

import psutil

from src.utils.helpers import format_bytes, is_windows


class DiskAnalyzer:

    def get_all_drives(self) -> list:
        """Get usage info for all mounted partitions."""
        drives = []
        for partition in psutil.disk_partitions(all=False):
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
                continue
        return drives

    def get_primary_drive(self) -> dict:
        """Get the C: drive (or first available as fallback)."""
        drives = self.get_all_drives()
        for drive in drives:
            if is_windows() and "C:" in drive["device"]:
                return drive
        return drives[0] if drives else self._empty_drive()

    def get_storage_summary(self) -> dict:
        """Aggregate stats across all drives."""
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
        """Simple 0-100 score based on free space on the primary drive."""
        primary = self.get_primary_drive()
        percent_used = primary.get("percent", 0)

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
        return {"score": score, "status": status, "percent_used": percent_used, "drive": primary.get("device", "Unknown")}

    def _empty_drive(self) -> dict:
        return {
            "device": "Unknown", "mountpoint": "/", "fstype": "unknown",
            "total": 0, "used": 0, "free": 0, "percent": 0,
            "total_display": "0 B", "used_display": "0 B", "free_display": "0 B"
        }
