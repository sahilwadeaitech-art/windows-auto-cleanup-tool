"""
Analytics panel - cleanup history and disk insights.
Shows charts, trends, and storage breakdown.
"""

import customtkinter as ctk

from src.utils.constants import Theme, Sizing
from src.utils.helpers import format_bytes, format_number, format_timestamp
from src.analytics.stats_tracker import StatsTracker
from src.analytics.disk_analyzer import DiskAnalyzer
from src.ui.components import SectionHeader, StatCard


class AnalyticsPanel(ctk.CTkScrollableFrame):
    """Analytics dashboard with cleanup history and storage insights."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.stats = StatsTracker()
        self.disk = DiskAnalyzer()

        self._build()

    def _build(self):
        """Build the analytics panel layout."""
        SectionHeader(self, title="Analytics", subtitle="Cleanup history and storage trends").pack(
            fill="x", pady=(0, Sizing.GAP_LG)
        )

        # Stats summary row
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, Sizing.GAP_LG))
        stats_frame.grid_columnconfigure((0, 1, 2), weight=1)

        lifetime = self.stats.get_lifetime_stats()

        StatCard(
            stats_frame,
            icon="📦",
            label="All-Time Cleaned",
            value=lifetime["total_cleaned_display"],
            accent=Theme.ACCENT_PRIMARY
        ).grid(row=0, column=0, sticky="ew", padx=(0, Sizing.GAP_SM))

        StatCard(
            stats_frame,
            icon="🔄",
            label="Total Cleanups",
            value=str(lifetime["cleanup_count"]),
            accent=Theme.ACCENT_SECONDARY
        ).grid(row=0, column=1, sticky="ew", padx=Sizing.GAP_SM)

        StatCard(
            stats_frame,
            icon="📅",
            label="Last Run",
            value=format_timestamp(lifetime["last_cleanup"]) if lifetime["last_cleanup"] else "Never",
            accent=Theme.ACCENT_HIGHLIGHT
        ).grid(row=0, column=2, sticky="ew", padx=(Sizing.GAP_SM, 0))

        # Weekly summary card
        self._build_weekly_card()

        # Storage breakdown
        self._build_storage_breakdown()

        # Cleanup history list
        self._build_history_list()

    def _build_weekly_card(self):
        """Weekly activity summary."""
        card = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
        card.pack(fill="x", pady=(0, Sizing.GAP_LG))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=Sizing.CARD_PADDING, pady=Sizing.CARD_PADDING)

        ctk.CTkLabel(
            inner,
            text="📈  This Week",
            font=ctk.CTkFont(size=Sizing.FONT_MD, weight="bold"),
            text_color=Theme.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 12))

        weekly = self.stats.get_weekly_summary()

        metrics_frame = ctk.CTkFrame(inner, fg_color="transparent")
        metrics_frame.pack(fill="x")
        metrics_frame.grid_columnconfigure((0, 1, 2), weight=1)

        metrics = [
            ("Cleanups", str(weekly["cleanups_count"])),
            ("Space Freed", weekly["bytes_display"]),
            ("Files Removed", format_number(weekly["total_files"])),
        ]

        for i, (label, value) in enumerate(metrics):
            metric_frame = ctk.CTkFrame(metrics_frame, fg_color="transparent")
            metric_frame.grid(row=0, column=i, sticky="ew")

            ctk.CTkLabel(
                metric_frame,
                text=value,
                font=ctk.CTkFont(size=Sizing.FONT_XL, weight="bold"),
                text_color=Theme.TEXT_PRIMARY
            ).pack(anchor="w")

            ctk.CTkLabel(
                metric_frame,
                text=label,
                font=ctk.CTkFont(size=Sizing.FONT_XS),
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w")

    def _build_storage_breakdown(self):
        """Detailed storage usage per drive."""
        SectionHeader(self, title="Storage Breakdown", subtitle="").pack(
            fill="x", pady=(0, Sizing.GAP_SM)
        )

        try:
            summary = self.disk.get_storage_summary()
            drives = summary.get("drives", [])

            for drive in drives:
                card = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
                card.pack(fill="x", pady=4)

                inner = ctk.CTkFrame(card, fg_color="transparent")
                inner.pack(fill="x", padx=16, pady=12)

                # Drive header
                header = ctk.CTkFrame(inner, fg_color="transparent")
                header.pack(fill="x")

                ctk.CTkLabel(
                    header,
                    text=f"💽  {drive['device']} ({drive['fstype']})",
                    font=ctk.CTkFont(size=Sizing.FONT_SM, weight="bold"),
                    text_color=Theme.TEXT_PRIMARY
                ).pack(side="left")

                ctk.CTkLabel(
                    header,
                    text=f"{drive['percent']}% used",
                    font=ctk.CTkFont(size=Sizing.FONT_XS),
                    text_color=Theme.WARNING if drive["percent"] > 80 else Theme.TEXT_MUTED
                ).pack(side="right")

                # Progress bar
                bar_color = Theme.ACCENT_PRIMARY
                if drive["percent"] > 80:
                    bar_color = Theme.WARNING
                if drive["percent"] > 90:
                    bar_color = Theme.ERROR

                bar = ctk.CTkProgressBar(
                    inner,
                    progress_color=bar_color,
                    fg_color=Theme.BG_PRIMARY,
                    height=6,
                    corner_radius=3
                )
                bar.pack(fill="x", pady=(8, 6))
                bar.set(drive["percent"] / 100)

                # Details
                details = ctk.CTkFrame(inner, fg_color="transparent")
                details.pack(fill="x")

                ctk.CTkLabel(
                    details,
                    text=f"Used: {drive['used_display']}  |  Free: {drive['free_display']}  |  Total: {drive['total_display']}",
                    font=ctk.CTkFont(size=Sizing.FONT_XS),
                    text_color=Theme.TEXT_MUTED
                ).pack(anchor="w")

        except Exception:
            ctk.CTkLabel(
                self,
                text="Unable to load disk information",
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w", pady=8)

    def _build_history_list(self):
        """Recent cleanup history entries."""
        SectionHeader(self, title="Recent Activity", subtitle="").pack(
            fill="x", pady=(Sizing.GAP_LG, Sizing.GAP_SM)
        )

        from src.utils.config import get_cleanup_history

        history = get_cleanup_history()
        history.reverse()  # Most recent first

        if not history:
            ctk.CTkLabel(
                self,
                text="No cleanup history yet. Run your first cleanup to start tracking.",
                font=ctk.CTkFont(size=Sizing.FONT_SM),
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w", pady=8)
            return

        for entry in history[:10]:
            row = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=8)
            row.pack(fill="x", pady=3)

            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="x", padx=14, pady=10)

            ctk.CTkLabel(
                inner,
                text=f"🧹 Cleaned {format_bytes(entry.get('bytes_cleaned', 0))}",
                font=ctk.CTkFont(size=Sizing.FONT_SM),
                text_color=Theme.TEXT_PRIMARY
            ).pack(side="left")

            ctk.CTkLabel(
                inner,
                text=format_timestamp(entry.get("timestamp", "")),
                font=ctk.CTkFont(size=Sizing.FONT_XS),
                text_color=Theme.TEXT_MUTED
            ).pack(side="right")

    def refresh(self):
        """Refresh analytics data."""
        pass
