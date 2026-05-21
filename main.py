"""
SystemFlow - Windows Auto Cleanup Tool
Entry point for the desktop application.

Author: Sahil Wade
"""

import sys
import os

# Ensure the project root is in the module search path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.ui.app_window import AppWindow
from src.utils.constants import Theme


def main():
    """Initialize and launch the SystemFlow application."""

    # CustomTkinter appearance settings
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")

    # Create and run the app
    app = AppWindow()

    # Set window icon if available (optional, won't crash if missing)
    try:
        icon_path = os.path.join(os.path.dirname(__file__), "assets", "icons", "app_icon.ico")
        if os.path.exists(icon_path):
            app.iconbitmap(icon_path)
    except Exception:
        pass

    app.mainloop()


if __name__ == "__main__":
    main()
