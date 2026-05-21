"""
System information service.
Gathers real-time system metrics for the dashboard.
"""

import platform
import psutil
from datetime import datetime, timedelta

from src.utils.helpers import format_bytes, is_windows, get_windows_version


class SystemInfo:
    """Provides system metrics and hardware information."""

    def get_overview(self) -> dict:
        """Get a complete system overview for the dashboard."""
        return {
            "os": self.get_os_info(),
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "uptime": self.get_uptime()
        }

    def get_os_info(self) -> dict:
        """Operating system details."""
        if is_windows():
            os_name = get_windows_version()
        else:
            os_name = f"{platform.system()} {platform.release()}"

        return {
            "name": os_name,
            "version": platform.version(),
            "architecture": platform.machine(),
            "hostname": platform.node()
        }

    def get_cpu_info(self) -> dict:
        """CPU usage and core count."""
        return {
            "usage_percent": psutil.cpu_percent(interval=0.5),
            "cores_physical": psutil.cpu_count(logical=False) or 0,
            "cores_logical": psutil.cpu_count(logical=True) or 0,
            "frequency": self._get_cpu_freq()
        }

    def get_memory_info(self) -> dict:
        """RAM usage statistics."""
        mem = psutil.virtual_memory()
        return {
            "total": mem.total,
            "used": mem.used,
            "available": mem.available,
            "percent": mem.percent,
            "total_display": format_bytes(mem.total),
            "used_display": format_bytes(mem.used),
            "available_display": format_bytes(mem.available)
        }

    def get_uptime(self) -> dict:
        """System uptime since last boot."""
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time

        # Format into days, hours, minutes
        days = uptime.days
        hours = uptime.seconds // 3600
        minutes = (uptime.seconds % 3600) // 60

        if days > 0:
            display = f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            display = f"{hours}h {minutes}m"
        else:
            display = f"{minutes}m"

        return {
            "boot_time": boot_time.isoformat(),
            "uptime_seconds": int(uptime.total_seconds()),
            "display": display
        }

    def get_process_count(self) -> int:
        """Number of currently running processes."""
        return len(psutil.pids())

    def get_top_memory_processes(self, limit: int = 5) -> list:
        """Get processes consuming the most memory."""
        processes = []

        for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                info = proc.info
                mem = info['memory_info']
                if mem:
                    processes.append({
                        "pid": info['pid'],
                        "name": info['name'],
                        "memory": mem.rss,
                        "memory_display": format_bytes(mem.rss)
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # Sort by memory usage, descending
        processes.sort(key=lambda x: x["memory"], reverse=True)
        return processes[:limit]

    def _get_cpu_freq(self) -> str:
        """Get CPU frequency as a display string."""
        try:
            freq = psutil.cpu_freq()
            if freq:
                return f"{freq.current:.0f} MHz"
        except (AttributeError, RuntimeError):
            pass
        return "N/A"
