"""
SystemFlow - main entry point.
Run this to launch the app.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.ui.app_window import AppWindow


def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")

    app = AppWindow()

    # try loading custom icon if it exists
    try:
        icon_path = os.path.join(os.path.dirname(__file__), "assets", "icons", "app_icon.ico")
        if os.path.exists(icon_path):
            app.iconbitmap(icon_path)
    except Exception:
        pass

    app.mainloop()


if __name__ == "__main__":
    main()
