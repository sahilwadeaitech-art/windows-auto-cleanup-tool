"""
Generates .txt cleanup reports saved to the reports/ folder.
"""

import os
from pathlib import Path
from datetime import datetime

from src.utils.constants import REPORTS_DIR, APP_NAME, APP_VERSION, APP_AUTHOR
from src.utils.helpers import format_bytes, format_number


class ReportGenerator:

    def __init__(self):
        REPORTS_DIR.mkdir(exist_ok=True)

    def generate_cleanup_report(self, cleanup_results: dict) -> str:
        """Write a cleanup summary report to disk. Returns the file path."""
        timestamp = datetime.now()
        filename = f"cleanup_report_{timestamp.strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = REPORTS_DIR / filename

        lines = [
            "=" * 60,
            f"  {APP_NAME} - Cleanup Report",
            f"  Generated: {timestamp.strftime('%B %d, %Y at %I:%M %p')}",
            "=" * 60, "",
            "--- Summary ---", "",
            f"  Total Space Freed:  {format_bytes(cleanup_results.get('total_freed', 0))}",
            f"  Files Removed:      {format_number(cleanup_results.get('total_files', 0))}",
            f"  Errors:             {cleanup_results.get('total_errors', 0)}",
            "", "--- Category Breakdown ---", ""
        ]

        for cat_name, cat_data in cleanup_results.get("categories", {}).items():
            display_name = cat_name.replace("_", " ").title()
            lines.append(f"  [{display_name}]")
            lines.append(f"    Files removed: {cat_data.get('files_removed', 0)}")
            lines.append(f"    Space freed:   {format_bytes(cat_data.get('bytes_freed', 0))}")
            if cat_data.get("errors", 0) > 0:
                lines.append(f"    Errors:        {cat_data['errors']}")
            if cat_data.get("skipped", 0) > 0:
                lines.append(f"    Skipped:       {cat_data['skipped']} (locked files)")
            lines.append("")

        lines.extend(["--- Info ---", "", f"  Tool:     {APP_NAME} v{APP_VERSION}", f"  Author:   {APP_AUTHOR}", f"  Platform: {self._get_platform_info()}", "", "=" * 60])

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
        except IOError as e:
            return f"Error saving report: {e}"
        return str(filepath)

    def get_recent_reports(self, limit: int = 10) -> list:
        reports = []
        try:
            for f in sorted(REPORTS_DIR.glob("*.txt"), key=os.path.getmtime, reverse=True):
                reports.append({"filename": f.name, "path": str(f), "size": f.stat().st_size, "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()})
                if len(reports) >= limit:
                    break
        except (OSError, PermissionError):
            pass
        return reports

    def _get_platform_info(self) -> str:
        import platform
        return f"{platform.system()} {platform.release()} ({platform.machine()})"
