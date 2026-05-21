"""
Sidebar navigation component.
Fixed left panel with nav items and branding footer.
"""

import customtkinter as ctk
from typing import Callable

from src.utils.constants import Theme, Sizing, APP_NAME, APP_VERSION


# Navigation items with labels and icons
NAV_ITEMS = [
    {"id": "dashboard", "label": "Dashboard", "icon": "⚡"},
    {"id": "cleanup", "label": "Cleanup", "icon": "🧹"},
    {"id": "analytics", "label": "Analytics", "icon": "📊"},
    {"id": "tools", "label": "Quick Tools", "icon": "🔧"},
    {"id": "settings", "label": "Settings", "icon": "⚙️"},
]


class Sidebar(ctk.CTkFrame):
    """Fixed navigation sidebar with hover effects and active state."""

    def __init__(self, parent, navigate_callback: Callable):
        super().__init__(
            parent,
            width=Sizing.SIDEBAR_WIDTH,
            fg_color=Theme.BG_SURFACE,
            corner_radius=0
        )
        self.grid_propagate(False)

        self._navigate = navigate_callback
        self._active_id = None
        self._buttons = {}

        self._build()

    def _build(self):
        """Construct the sidebar layout."""
        # App branding at top
        brand_frame = ctk.CTkFrame(self, fg_color="transparent")
        brand_frame.pack(fill="x", padx=16, pady=(24, 8))

        ctk.CTkLabel(
            brand_frame,
            text=f"⚡ {APP_NAME}",
            font=ctk.CTkFont(size=Sizing.FONT_LG, weight="bold"),
            text_color=Theme.ACCENT_PRIMARY
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_frame,
            text=f"v{APP_VERSION}",
            font=ctk.CTkFont(size=Sizing.FONT_XS),
            text_color=Theme.TEXT_MUTED
        ).pack(anchor="w", pady=(2, 0))

        # Separator
        separator = ctk.CTkFrame(self, fg_color=Theme.BORDER, height=1)
        separator.pack(fill="x", padx=16, pady=(16, 12))

        # Navigation items
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="x", padx=10)

        for item in NAV_ITEMS:
            btn = self._create_nav_button(nav_frame, item)
            btn.pack(fill="x", pady=2)
            self._buttons[item["id"]] = btn

        # Spacer
        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        # Footer with system info hint
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=16, pady=(0, 16))

        ctk.CTkLabel(
            footer,
            text="Windows Optimization",
            font=ctk.CTkFont(size=Sizing.FONT_XS),
            text_color=Theme.TEXT_DISABLED
        ).pack(anchor="w")

    def _create_nav_button(self, parent, item: dict) -> ctk.CTkButton:
        """Create a single navigation button with icon and label."""
        btn = ctk.CTkButton(
            parent,
            text=f"  {item['icon']}  {item['label']}",
            font=ctk.CTkFont(size=Sizing.FONT_MD),
            fg_color="transparent",
            hover_color=Theme.BG_ELEVATED,
            text_color=Theme.TEXT_MUTED,
            anchor="w",
            height=40,
            corner_radius=Sizing.BTN_RADIUS,
            command=lambda id=item["id"]: self._navigate(id)
        )
        return btn

    def set_active(self, item_id: str):
        """Update visual state to highlight the active nav item."""
        # Reset previous active button
        if self._active_id and self._active_id in self._buttons:
            self._buttons[self._active_id].configure(
                fg_color="transparent",
                text_color=Theme.TEXT_MUTED
            )

        # Highlight new active button
        if item_id in self._buttons:
            self._buttons[item_id].configure(
                fg_color=Theme.BG_ELEVATED,
                text_color=Theme.TEXT_PRIMARY
            )

        self._active_id = item_id
