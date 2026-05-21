"""
Quick Tools panel - system utility actions and startup viewer.
One-click buttons for common maintenance tasks.
"""

import customtkinter as ctk
import threading

from src.utils.constants import Theme, Sizing
from src.optimization.quick_actions import QuickActions
from src.optimization.startup_manager import StartupManager
from src.ui.components import SectionHeader, ActionButton


class ToolsPanel(ctk.CTkScrollableFrame):
    """Quick tools interface with action grid and startup viewer."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.quick_actions = QuickActions()
        self.startup_mgr = StartupManager()

        self._build()

    def _build(self):
        """Build the tools panel layout."""
        SectionHeader(self, title="Quick Tools", subtitle="One-click system maintenance utilities").pack(
            fill="x", pady=(0, Sizing.GAP_LG)
        )

        # Quick actions grid
        self._build_actions_grid()

        # Status feedback
        self._status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._status_frame.pack(fill="x", pady=(0, Sizing.GAP_LG))

        self._status_label = ctk.CTkLabel(
            self._status_frame,
            text="",
            font=ctk.CTkFont(size=Sizing.FONT_SM),
            text_color=Theme.TEXT_MUTED
        )
        self._status_label.pack(anchor="w")

        # Startup applications section
        self._build_startup_section()

    def _build_actions_grid(self):
        """Create the grid of quick action buttons."""
        actions = self.quick_actions.get_available_actions()

        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="x", pady=(0, Sizing.GAP_MD))

        # 2 columns layout
        grid_frame.grid_columnconfigure((0, 1), weight=1)

        for idx, action in enumerate(actions):
            row = idx // 2
            col = idx % 2

            card = ctk.CTkFrame(grid_frame, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
            card.grid(row=row, column=col, sticky="ew", padx=4, pady=4)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="x", padx=14, pady=12)

            # Info
            info_frame = ctk.CTkFrame(inner, fg_color="transparent")
            info_frame.pack(fill="x", pady=(0, 8))

            ctk.CTkLabel(
                info_frame,
                text=f"{action['icon']}  {action['name']}",
                font=ctk.CTkFont(size=Sizing.FONT_SM, weight="bold"),
                text_color=Theme.TEXT_PRIMARY
            ).pack(anchor="w")

            ctk.CTkLabel(
                info_frame,
                text=action["description"],
                font=ctk.CTkFont(size=Sizing.FONT_XS),
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w")

            # Admin badge if needed
            if action.get("requires_admin"):
                ctk.CTkLabel(
                    info_frame,
                    text="⚠️ Requires Admin",
                    font=ctk.CTkFont(size=10),
                    text_color=Theme.WARNING
                ).pack(anchor="w", pady=(2, 0))

            # Execute button
            btn = ctk.CTkButton(
                inner,
                text="Run",
                width=70,
                height=28,
                font=ctk.CTkFont(size=Sizing.FONT_XS, weight="bold"),
                fg_color=Theme.ACCENT_PRIMARY,
                hover_color="#0d9668",
                corner_radius=6,
                command=lambda aid=action["id"]: self._execute_action(aid)
            )
            btn.pack(anchor="w")

    def _build_startup_section(self):
        """Build the startup applications viewer."""
        SectionHeader(self, title="Startup Applications", subtitle="Programs that run when Windows boots").pack(
            fill="x", pady=(Sizing.GAP_SM, Sizing.GAP_SM)
        )

        items = self.startup_mgr.get_startup_items()

        if not items:
            ctk.CTkLabel(
                self,
                text="No startup items detected",
                font=ctk.CTkFont(size=Sizing.FONT_SM),
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w", pady=8)
            return

        # Startup count summary
        summary = self.startup_mgr.get_startup_summary()
        ctk.CTkLabel(
            self,
            text=f"Found {summary['total']} startup items ({summary['registry_user']} user, {summary['registry_system']} system, {summary['folder']} folder)",
            font=ctk.CTkFont(size=Sizing.FONT_XS),
            text_color=Theme.TEXT_MUTED
        ).pack(anchor="w", pady=(0, 8))

        # List items
        for item in items[:10]:  # Cap at 10 for performance
            row = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=8)
            row.pack(fill="x", pady=2)

            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="x", padx=14, pady=8)

            # Name and source
            ctk.CTkLabel(
                inner,
                text=item["name"],
                font=ctk.CTkFont(size=Sizing.FONT_SM, weight="bold"),
                text_color=Theme.TEXT_PRIMARY
            ).pack(side="left")

            ctk.CTkLabel(
                inner,
                text=item["source"],
                font=ctk.CTkFont(size=Sizing.FONT_XS),
                text_color=Theme.TEXT_MUTED
            ).pack(side="right")

    def _execute_action(self, action_id: str):
        """Run a quick action and show feedback."""
        self._status_label.configure(
            text=f"⏳ Running {action_id.replace('_', ' ')}...",
            text_color=Theme.ACCENT_SECONDARY
        )
        self.update()

        def run():
            result = self.quick_actions.execute(action_id)
            self.after(0, lambda: self._show_result(result))

        thread = threading.Thread(target=run, daemon=True)
        thread.start()

    def _show_result(self, result: dict):
        """Display the result of a quick action."""
        if result.get("success"):
            self._status_label.configure(
                text=f"✅ {result['message']}",
                text_color=Theme.ACCENT_PRIMARY
            )
        else:
            self._status_label.configure(
                text=f"❌ {result['message']}",
                text_color=Theme.ERROR
            )

        # Clear status after 5 seconds
        self.after(5000, lambda: self._status_label.configure(text=""))

    def refresh(self):
        """Refresh on panel navigation."""
        pass
