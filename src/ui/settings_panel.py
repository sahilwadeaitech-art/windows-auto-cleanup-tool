"""
Settings panel — preferences toggles and about info.
"""

import customtkinter as ctk

from src.utils.constants import Theme, Sizing, APP_NAME, APP_VERSION, APP_AUTHOR
from src.utils.config import load_config, save_config
from src.ui.components import SectionHeader


class SettingsPanel(ctk.CTkScrollableFrame):
    """Application settings and preferences."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._build()

    def _build(self):
        """Build the settings layout."""
        SectionHeader(self, title="Settings", subtitle="Configure cleanup preferences").pack(
            fill="x", pady=(0, Sizing.GAP_LG)
        )

        config = load_config()
        prefs = config.get("preferences", {})

        # Preferences section
        self._build_preference_toggles(prefs)

        # About section
        self._build_about_section()

    def _build_preference_toggles(self, prefs: dict):
        """Build preference toggle options."""
        card = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
        card.pack(fill="x", pady=(0, Sizing.GAP_LG))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=Sizing.CARD_PADDING, pady=Sizing.CARD_PADDING)

        ctk.CTkLabel(
            inner, text="Preferences",
            font=ctk.CTkFont(size=Sizing.FONT_MD, weight="bold"),
            text_color=Theme.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 12))

        self._pref_vars = {}

        options = [
            ("confirm_before_cleanup", "Confirm before cleanup", "Ask for confirmation before deleting files"),
            ("generate_reports", "Generate reports", "Save a text report after each cleanup"),
            ("show_animations", "Show animations", "Enable smooth UI transitions and effects"),
        ]

        for key, label, desc in options:
            row = ctk.CTkFrame(inner, fg_color="transparent")
            row.pack(fill="x", pady=6)

            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True)

            ctk.CTkLabel(
                left, text=label,
                font=ctk.CTkFont(size=Sizing.FONT_SM),
                text_color=Theme.TEXT_PRIMARY
            ).pack(anchor="w")

            ctk.CTkLabel(
                left, text=desc,
                font=ctk.CTkFont(size=Sizing.FONT_XS),
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w")

            var = ctk.BooleanVar(value=prefs.get(key, True))
            self._pref_vars[key] = var

            toggle = ctk.CTkSwitch(
                row, text="", variable=var,
                progress_color=Theme.ACCENT_PRIMARY,
                button_color=Theme.TEXT_PRIMARY,
                fg_color=Theme.BG_PRIMARY,
                command=self._save_preferences
            )
            toggle.pack(side="right")

    def _build_about_section(self):
        """About the application."""
        card = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
        card.pack(fill="x")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=Sizing.CARD_PADDING, pady=Sizing.CARD_PADDING)

        ctk.CTkLabel(
            inner, text=f"⚡ {APP_NAME}",
            font=ctk.CTkFont(size=Sizing.FONT_LG, weight="bold"),
            text_color=Theme.ACCENT_PRIMARY
        ).pack(anchor="w")

        ctk.CTkLabel(
            inner, text=f"Version {APP_VERSION}",
            font=ctk.CTkFont(size=Sizing.FONT_SM),
            text_color=Theme.TEXT_MUTED
        ).pack(anchor="w", pady=(4, 0))

        ctk.CTkLabel(
            inner, text=f"Developed by {APP_AUTHOR}",
            font=ctk.CTkFont(size=Sizing.FONT_SM),
            text_color=Theme.TEXT_MUTED
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkLabel(
            inner,
            text="A lightweight Windows optimization utility for everyday system maintenance.",
            font=ctk.CTkFont(size=Sizing.FONT_XS),
            text_color=Theme.TEXT_DISABLED,
            wraplength=400
        ).pack(anchor="w", pady=(8, 0))

    def _save_preferences(self):
        """Persist preference changes to config."""
        config = load_config()
        for key, var in self._pref_vars.items():
            config.setdefault("preferences", {})[key] = var.get()
        save_config(config)

    def refresh(self):
        pass
