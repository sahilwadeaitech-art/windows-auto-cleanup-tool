"""
Recycle Bin cleanup via PowerShell.
Uses COM objects to estimate size, then Clear-RecycleBin to empty.
"""

import subprocess
from typing import Callable

from src.utils.helpers import is_windows, run_command


class RecycleBinCleaner:
    """Handles scanning and emptying the Windows Recycle Bin."""

    def scan(self) -> dict:
        """
        Estimate Recycle Bin contents.
        Note: Exact size estimation requires COM/shell integration,
        so we use a simplified approach via PowerShell.
        """
        results = {
            "total_size": 0,
            "file_count": 0,
            "available": is_windows()
        }

        if not is_windows():
            return results

        # Use PowerShell to query Recycle Bin contents
        ps_script = (
            "(New-Object -ComObject Shell.Application).Namespace(0x0a).Items() | "
            "Measure-Object -Property Size -Sum | "
            "Select-Object Count, Sum"
        )

        try:
            result = subprocess.run(
                ["powershell", "-Command", ps_script],
                capture_output=True,
                text=True,
                timeout=15
            )

            if result.returncode == 0:
                output = result.stdout.strip()
                # Parse the PowerShell output
                for line in output.splitlines():
                    line = line.strip()
                    if line.startswith("Count") or line.startswith("---"):
                        continue
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            results["file_count"] = int(parts[0])
                            results["total_size"] = int(parts[1]) if parts[1] != "" else 0
                        except (ValueError, IndexError):
                            pass

        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            # PowerShell not available or timed out
            pass

        return results

    def clean(self, progress_callback: Callable = None) -> dict:
        """
        Empty the Recycle Bin.
        Uses PowerShell Clear-RecycleBin for a clean operation.
        """
        results = {
            "success": False,
            "bytes_freed": 0,
            "files_removed": 0,
            "error": None
        }

        if not is_windows():
            results["error"] = "Only available on Windows"
            return results

        # Get current size before emptying
        scan_results = self.scan()
        estimated_size = scan_results["total_size"]
        estimated_files = scan_results["file_count"]

        if progress_callback:
            progress_callback(0, 1)

        # Empty the recycle bin (force, no confirmation)
        try:
            result = subprocess.run(
                ["powershell", "-Command", "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"],
                capture_output=True,
                text=True,
                timeout=60
            )

            if progress_callback:
                progress_callback(1, 1)

            # Clear-RecycleBin returns 0 even if bin was empty
            results["success"] = True
            results["bytes_freed"] = estimated_size
            results["files_removed"] = estimated_files

        except subprocess.TimeoutExpired:
            results["error"] = "Operation timed out"
        except FileNotFoundError:
            results["error"] = "PowerShell not found"
        except OSError as e:
            results["error"] = str(e)

        return results
