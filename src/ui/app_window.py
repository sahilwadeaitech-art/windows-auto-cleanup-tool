"""
Main application window.
Sets up the root CustomTkinter window, sidebar navigation, and content area.
"""

import customtkinter as ctk

from src.utils.constants import Theme, Sizing, APP_NAME, APP_VERSION
from src.ui.sidebar import Sidebar
from src.ui.dashboard_panel import DashboardPanel
from src.ui.cleanup_panel import CleanupPanel
from src.ui.analytics_panel import AnalyticsPanel
from src.ui.tools_panel import ToolsPanel
from src.ui.settings_panel import SettingsPanel


class AppWindow(ctk.CTk):
    """
    Root application window for SystemFlow.
    Manages navigation between panels and overall layout.
    """

    def __init__(self):
        super().__init__()

        # Window setup
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(fg_color=Theme.BG_PRIMARY)

        # Center on screen
        self._center_window(1100, 700)

        # Track the active panel
        self._current_panel = None
        self._panels = {}

        self._build_layout()
        self._navigate_to("dashboard")

    def _center_window(self, width: int, height: int):
        """Position window in the center of the screen."""
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_layout(self):
        """Construct the main layout: sidebar + content area."""
        # Main container
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = Sidebar(self, navigate_callback=self._navigate_to)
        self.sidebar.grid(row=0, column=0, sticky="nsw", padx=0, pady=0)

        # Content area (right side)
        self.content_frame = ctk.CTkFrame(
            self,
            fg_color=Theme.BG_PRIMARY,
            corner_radius=0
        )
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

    def _navigate_to(self, panel_name: str):
        """Switch the active content panel."""
        # Hide current panel
        if self._current_panel:
            self._current_panel.grid_forget()

        # Create panel if not cached
        if panel_name not in self._panels:
            self._panels[panel_name] = self._create_panel(panel_name)

        # Show the new panel
        panel = self._panels[panel_name]
        panel.grid(row=0, column=0, sticky="nsew", padx=Sizing.GAP_LG, pady=Sizing.GAP_LG)
        self._current_panel = panel

        # Refresh panel data if it has a refresh method
        if hasattr(panel, "refresh"):
            panel.refresh()

        # Update sidebar highlight
        self.sidebar.set_active(panel_name)

    def _create_panel(self, name: str) -> ctk.CTkFrame:
        """Factory method for creating panel instances."""
        panel_map = {
            "dashboard": DashboardPanel,
            "cleanup": CleanupPanel,
            "analytics": AnalyticsPanel,
            "tools": ToolsPanel,
            "settings": SettingsPanel,
        }

        panel_class = panel_map.get(name, DashboardPanel)
        return panel_class(self.content_frame)
