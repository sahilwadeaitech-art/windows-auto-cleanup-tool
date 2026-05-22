"""
System info gathering — CPU, RAM, uptime, OS details.
Used by the dashboard panel.
"""

import platform
import psutil
from datetime import datetime

from src.utils.helpers import format_bytes, is_windows, get_windows_version


class SystemInfo:

    def get_overview(self) -> dict:
        return {
            "os": self.get_os_info(),
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "uptime": self.get_uptime()
        }

    def get_os_info(self) -> dict:
        os_name = get_windows_version() if is_windows() else f"{platform.system()} {platform.release()}"
        return {"name": os_name, "version": platform.version(), "architecture": platform.machine(), "hostname": platform.node()}

    def get_cpu_info(self) -> dict:
        return {
            "usage_percent": psutil.cpu_percent(interval=0.5),
            "cores_physical": psutil.cpu_count(logical=False) or 0,
            "cores_logical": psutil.cpu_count(logical=True) or 0,
            "frequency": self._get_cpu_freq()
        }

    def get_memory_info(self) -> dict:
        mem = psutil.virtual_memory()
        return {
            "total": mem.total, "used": mem.used, "available": mem.available, "percent": mem.percent,
            "total_display": format_bytes(mem.total), "used_display": format_bytes(mem.used), "available_display": format_bytes(mem.available)
        }

    def get_uptime(self) -> dict:
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time
        days = uptime.days
        hours = uptime.seconds // 3600
        minutes = (uptime.seconds % 3600) // 60

        if days > 0:
            display = f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            display = f"{hours}h {minutes}m"
        else:
            display = f"{minutes}m"

        return {"boot_time": boot_time.isoformat(), "uptime_seconds": int(uptime.total_seconds()), "display": display}

    def get_process_count(self) -> int:
        return len(psutil.pids())

    def get_top_memory_processes(self, limit: int = 5) -> list:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                info = proc.info
                mem = info['memory_info']
                if mem:
                    processes.append({"pid": info['pid'], "name": info['name'], "memory": mem.rss, "memory_display": format_bytes(mem.rss)})
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        processes.sort(key=lambda x: x["memory"], reverse=True)
        return processes[:limit]

    def _get_cpu_freq(self) -> str:
        try:
            freq = psutil.cpu_freq()
            if freq:
                return f"{freq.current:.0f} MHz"
        except (AttributeError, RuntimeError):
            pass
        return "N/A"
