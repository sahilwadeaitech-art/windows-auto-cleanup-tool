"""
Report generation service.
Creates text-based cleanup reports with timestamps and details.
"""

import os
from pathlib import Path
from datetime import datetime

from src.utils.constants import REPORTS_DIR, APP_NAME, APP_VERSION, APP_AUTHOR
from src.utils.helpers import format_bytes, format_number


class ReportGenerator:
    """Generates cleanup summary reports in plain text format."""

    def __init__(self):
        # Ensure reports directory exists
        REPORTS_DIR.mkdir(exist_ok=True)

    def generate_cleanup_report(self, cleanup_results: dict) -> str:
        """
        Generate a detailed cleanup report and save to disk.

        Args:
            cleanup_results: Results dict from CleanupManager.run_cleanup()

        Returns:
            Path to the saved report file.
        """
        timestamp = datetime.now()
        filename = f"cleanup_report_{timestamp.strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = REPORTS_DIR / filename

        report_lines = [
            "=" * 60,
            f"  {APP_NAME} - Cleanup Report",
            f"  Generated: {timestamp.strftime('%B %d, %Y at %I:%M %p')}",
            "=" * 60,
            "",
            "─── Summary ───────────────────────────────────────────────",
            "",
            f"  Total Space Freed:  {format_bytes(cleanup_results.get('total_freed', 0))}",
            f"  Files Removed:      {format_number(cleanup_results.get('total_files', 0))}",
            f"  Errors:             {cleanup_results.get('total_errors', 0)}",
            "",
            "─── Category Breakdown ────────────────────────────────────",
            ""
        ]

        # Per-category details
        categories = cleanup_results.get("categories", {})
        for cat_name, cat_data in categories.items():
            display_name = cat_name.replace("_", " ").title()
            report_lines.append(f"  [{display_name}]")
            report_lines.append(f"    Files removed: {cat_data.get('files_removed', 0)}")
            report_lines.append(f"    Space freed:   {format_bytes(cat_data.get('bytes_freed', 0))}")

            if cat_data.get("errors", 0) > 0:
                report_lines.append(f"    Errors:        {cat_data['errors']}")
            if cat_data.get("skipped", 0) > 0:
                report_lines.append(f"    Skipped:       {cat_data['skipped']} (locked files)")

            report_lines.append("")

        # Footer
        report_lines.extend([
            "─── System Info ───────────────────────────────────────────",
            "",
            f"  Tool:     {APP_NAME} v{APP_VERSION}",
            f"  Author:   {APP_AUTHOR}",
            f"  Platform: {self._get_platform_info()}",
            "",
            "=" * 60,
            f"  Report saved to: {filepath}",
            "=" * 60,
        ])

        # Write to file
        report_content = "\n".join(report_lines)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(report_content)
        except IOError as e:
            return f"Error saving report: {e}"

        return str(filepath)

    def generate_optimization_summary(self, scan_results: dict) -> str:
        """
        Generate a scan summary showing potential cleanup savings.
        Useful as a pre-cleanup overview.
        """
        timestamp = datetime.now()
        filename = f"scan_summary_{timestamp.strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = REPORTS_DIR / filename

        lines = [
            "=" * 60,
            f"  {APP_NAME} - Optimization Summary",
            f"  Scanned: {timestamp.strftime('%B %d, %Y at %I:%M %p')}",
            "=" * 60,
            "",
            f"  Estimated Recoverable Space: {format_bytes(scan_results.get('total_size', 0))}",
            f"  Total Files Found:           {format_number(scan_results.get('total_files', 0))}",
            "",
            "─── Breakdown by Category ─────────────────────────────────",
            ""
        ]

        categories = scan_results.get("categories", {})
        for cat_name, cat_data in categories.items():
            display_name = cat_name.replace("_", " ").title()
            size = cat_data.get("total_size", 0)
            files = cat_data.get("file_count", 0)
            lines.append(f"  {display_name:<25} {format_bytes(size):>10}  ({format_number(files)} files)")

        lines.extend([
            "",
            "─── Recommendation ────────────────────────────────────────",
            "",
            "  Run a full cleanup to reclaim the space listed above.",
            "  Low-risk items (temp files, browser cache) can be safely removed.",
            "  Review medium-risk items (Recycle Bin) before cleaning.",
            "",
            "=" * 60,
        ])

        report_content = "\n".join(lines)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(report_content)
        except IOError:
            pass

        return str(filepath)

    def get_recent_reports(self, limit: int = 10) -> list:
        """List the most recent report files."""
        reports = []

        try:
            for f in sorted(REPORTS_DIR.glob("*.txt"), key=os.path.getmtime, reverse=True):
                reports.append({
                    "filename": f.name,
                    "path": str(f),
                    "size": f.stat().st_size,
                    "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
                })
                if len(reports) >= limit:
                    break
        except (OSError, PermissionError):
            pass

        return reports

    def _get_platform_info(self) -> str:
        """Get basic platform string for report footer."""
        import platform
        return f"{platform.system()} {platform.release()} ({platform.machine()})"
