"""
Dashboard panel - main landing view.
Shows system overview, quick stats, health score, and recent activity.
"""

import customtkinter as ctk
import threading

from src.utils.constants import Theme, Sizing
from src.utils.helpers import format_bytes, format_timestamp
from src.utils.config import load_config
from src.analytics.disk_analyzer import DiskAnalyzer
from src.services.system_info import SystemInfo
from src.ui.components import StatCard, SectionHeader


class DashboardPanel(ctk.CTkScrollableFrame):
    """Main dashboard with system overview and quick statistics."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.disk_analyzer = DiskAnalyzer()
        self.system_info = SystemInfo()

        self._build()

    def _build(self):
        """Construct the dashboard layout."""
        # Header
        SectionHeader(self, title="Dashboard", subtitle="System overview and health status").pack(
            fill="x", pady=(0, Sizing.GAP_LG)
        )

        # Top stats row
        self._stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._stats_frame.pack(fill="x", pady=(0, Sizing.GAP_LG))
        self._stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self._build_stat_cards()

        # Middle row: Health score + System info
        mid_frame = ctk.CTkFrame(self, fg_color="transparent")
        mid_frame.pack(fill="x", pady=(0, Sizing.GAP_LG))
        mid_frame.grid_columnconfigure(0, weight=1)
        mid_frame.grid_columnconfigure(1, weight=1)

        self._build_health_card(mid_frame)
        self._build_system_card(mid_frame)

        # Storage overview
        self._build_storage_section()

    def _build_stat_cards(self):
        """Create the top row of quick stat cards."""
        config = load_config()

        # Total cleaned
        total_cleaned = config.get("total_cleaned_bytes", 0)
        self.card_cleaned = StatCard(
            self._stats_frame,
            icon="🧹",
            label="Total Cleaned",
            value=format_bytes(total_cleaned),
            accent=Theme.ACCENT_PRIMARY
        )
        self.card_cleaned.grid(row=0, column=0, sticky="ew", padx=(0, Sizing.GAP_SM))

        # Cleanup count
        cleanup_count = config.get("cleanup_count", 0)
        self.card_count = StatCard(
            self._stats_frame,
            icon="🔄",
            label="Cleanups Run",
            value=str(cleanup_count),
            accent=Theme.ACCENT_SECONDARY
        )
        self.card_count.grid(row=0, column=1, sticky="ew", padx=(Sizing.GAP_SM, Sizing.GAP_SM))

        # Last cleanup
        last_cleanup = config.get("last_cleanup")
        self.card_last = StatCard(
            self._stats_frame,
            icon="🕐",
            label="Last Cleanup",
            value=format_timestamp(last_cleanup) if last_cleanup else "Never",
            accent=Theme.ACCENT_HIGHLIGHT
        )
        self.card_last.grid(row=0, column=2, sticky="ew", padx=(Sizing.GAP_SM, Sizing.GAP_SM))

        # Disk health (quick)
        try:
            health = self.disk_analyzer.get_health_score()
            health_value = f"{health['score']}/100"
            health_color = self._score_color(health["score"])
        except Exception:
            health_value = "N/A"
            health_color = Theme.TEXT_MUTED

        self.card_health = StatCard(
            self._stats_frame,
            icon="💚",
            label="Disk Health",
            value=health_value,
            accent=health_color
        )
        self.card_health.grid(row=0, column=3, sticky="ew", padx=(Sizing.GAP_SM, 0))

    def _build_health_card(self, parent):
        """Health score visualization card."""
        card = ctk.CTkFrame(parent, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, Sizing.GAP_SM), pady=0)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=Sizing.CARD_PADDING, pady=Sizing.CARD_PADDING)

        ctk.CTkLabel(
            inner,
            text="System Health",
            font=ctk.CTkFont(size=Sizing.FONT_MD, weight="bold"),
            text_color=Theme.TEXT_PRIMARY
        ).pack(anchor="w")

        try:
            health = self.disk_analyzer.get_health_score()
            score = health["score"]
            status = health["status"].title()
        except Exception:
            score = 0
            status = "Unknown"

        # Score display
        score_frame = ctk.CTkFrame(inner, fg_color="transparent")
        score_frame.pack(fill="x", pady=(16, 8))

        ctk.CTkLabel(
            score_frame,
            text=str(score),
            font=ctk.CTkFont(size=Sizing.FONT_DISPLAY, weight="bold"),
            text_color=self._score_color(score)
        ).pack(side="left")

        ctk.CTkLabel(
            score_frame,
            text=f" / 100  •  {status}",
            font=ctk.CTkFont(size=Sizing.FONT_MD),
            text_color=Theme.TEXT_MUTED
        ).pack(side="left", pady=(10, 0))

        # Progress bar
        progress = ctk.CTkProgressBar(
            inner,
            progress_color=self._score_color(score),
            fg_color=Theme.BG_PRIMARY,
            height=8,
            corner_radius=4
        )
        progress.pack(fill="x", pady=(8, 0))
        progress.set(score / 100)

    def _build_system_card(self, parent):
        """System information summary card."""
        card = ctk.CTkFrame(parent, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
        card.grid(row=0, column=1, sticky="nsew", padx=(Sizing.GAP_SM, 0), pady=0)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=Sizing.CARD_PADDING, pady=Sizing.CARD_PADDING)

        ctk.CTkLabel(
            inner,
            text="System Info",
            font=ctk.CTkFont(size=Sizing.FONT_MD, weight="bold"),
            text_color=Theme.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 12))

        # System metrics
        try:
            overview = self.system_info.get_overview()
            os_info = overview["os"]
            mem = overview["memory"]
            cpu = overview["cpu"]
            uptime = overview["uptime"]

            info_items = [
                ("OS", os_info["name"]),
                ("CPU", f"{cpu['usage_percent']}% ({cpu['cores_logical']} threads)"),
                ("Memory", f"{mem['used_display']} / {mem['total_display']} ({mem['percent']}%)"),
                ("Uptime", uptime["display"]),
            ]
        except Exception:
            info_items = [
                ("OS", "Windows"),
                ("CPU", "N/A"),
                ("Memory", "N/A"),
                ("Uptime", "N/A"),
            ]

        for label, value in info_items:
            row = ctk.CTkFrame(inner, fg_color="transparent")
            row.pack(fill="x", pady=3)

            ctk.CTkLabel(
                row,
                text=label,
                font=ctk.CTkFont(size=Sizing.FONT_SM),
                text_color=Theme.TEXT_MUTED,
                width=70
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=value,
                font=ctk.CTkFont(size=Sizing.FONT_SM),
                text_color=Theme.TEXT_PRIMARY
            ).pack(side="left")

    def _build_storage_section(self):
        """Storage usage overview with drive bars."""
        SectionHeader(self, title="Storage", subtitle="Drive usage overview").pack(
            fill="x", pady=(Sizing.GAP_MD, Sizing.GAP_SM)
        )

        storage_card = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
        storage_card.pack(fill="x")

        inner = ctk.CTkFrame(storage_card, fg_color="transparent")
        inner.pack(fill="x", padx=Sizing.CARD_PADDING, pady=Sizing.CARD_PADDING)

        try:
            drives = self.disk_analyzer.get_all_drives()

            for drive in drives[:4]:  # Show max 4 drives
                drive_frame = ctk.CTkFrame(inner, fg_color="transparent")
                drive_frame.pack(fill="x", pady=6)

                # Drive label
                label_row = ctk.CTkFrame(drive_frame, fg_color="transparent")
                label_row.pack(fill="x")

                ctk.CTkLabel(
                    label_row,
                    text=f"💽 {drive['device']}",
                    font=ctk.CTkFont(size=Sizing.FONT_SM, weight="bold"),
                    text_color=Theme.TEXT_PRIMARY
                ).pack(side="left")

                ctk.CTkLabel(
                    label_row,
                    text=f"{drive['free_display']} free of {drive['total_display']}",
                    font=ctk.CTkFont(size=Sizing.FONT_XS),
                    text_color=Theme.TEXT_MUTED
                ).pack(side="right")

                # Usage bar
                bar_color = Theme.ACCENT_PRIMARY if drive["percent"] < 80 else Theme.WARNING
                if drive["percent"] > 90:
                    bar_color = Theme.ERROR

                bar = ctk.CTkProgressBar(
                    drive_frame,
                    progress_color=bar_color,
                    fg_color=Theme.BG_PRIMARY,
                    height=6,
                    corner_radius=3
                )
                bar.pack(fill="x", pady=(4, 0))
                bar.set(drive["percent"] / 100)

        except Exception as e:
            ctk.CTkLabel(
                inner,
                text="Unable to read disk information",
                text_color=Theme.TEXT_MUTED
            ).pack()

    def _score_color(self, score: int) -> str:
        """Map a health score to a color."""
        if score >= 80:
            return Theme.ACCENT_PRIMARY
        elif score >= 60:
            return Theme.ACCENT_HIGHLIGHT
        elif score >= 40:
            return Theme.WARNING
        else:
            return Theme.ERROR

    def refresh(self):
        """Refresh dashboard data (called on navigation)."""
        # For now, the dashboard is built statically on creation.
        # Future: implement live refresh with threading
        pass
