"""
Reusable UI components.
Shared widgets used across multiple panels.
"""

import customtkinter as ctk
from src.utils.constants import Theme, Sizing


class StatCard(ctk.CTkFrame):
    """
    Small statistics card with icon, label, and value.
    Used in the dashboard top row.
    """

    def __init__(self, parent, icon: str, label: str, value: str, accent: str = Theme.ACCENT_PRIMARY):
        super().__init__(parent, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=14)

        # Top row: icon + label
        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack(fill="x")

        ctk.CTkLabel(
            top_row,
            text=icon,
            font=ctk.CTkFont(size=16)
        ).pack(side="left")

        ctk.CTkLabel(
            top_row,
            text=f"  {label}",
            font=ctk.CTkFont(size=Sizing.FONT_XS),
            text_color=Theme.TEXT_MUTED
        ).pack(side="left")

        # Value
        self._value_label = ctk.CTkLabel(
            inner,
            text=value,
            font=ctk.CTkFont(size=Sizing.FONT_XL, weight="bold"),
            text_color=accent
        )
        self._value_label.pack(anchor="w", pady=(6, 0))

    def update_value(self, value: str, color: str = None):
        """Update the displayed value."""
        self._value_label.configure(text=value)
        if color:
            self._value_label.configure(text_color=color)


class SectionHeader(ctk.CTkFrame):
    """Section header with title and optional subtitle."""

    def __init__(self, parent, title: str, subtitle: str = ""):
        super().__init__(parent, fg_color="transparent")

        ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=Sizing.FONT_XXL, weight="bold"),
            text_color=Theme.TEXT_PRIMARY
        ).pack(anchor="w")

        if subtitle:
            ctk.CTkLabel(
                self,
                text=subtitle,
                font=ctk.CTkFont(size=Sizing.FONT_SM),
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w", pady=(2, 0))


class ActionButton(ctk.CTkButton):
    """Styled action button with consistent look."""

    def __init__(self, parent, text: str, command=None, style: str = "primary", **kwargs):
        colors = {
            "primary": (Theme.ACCENT_PRIMARY, "#0d9668"),
            "secondary": (Theme.BG_ELEVATED, Theme.BORDER_LIGHT),
            "warning": (Theme.WARNING, "#d97706"),
            "danger": (Theme.ERROR, "#dc2626"),
        }

        fg, hover = colors.get(style, colors["primary"])

        super().__init__(
            parent,
            text=text,
            command=command,
            fg_color=fg,
            hover_color=hover,
            text_color=Theme.TEXT_PRIMARY if style == "primary" else Theme.TEXT_PRIMARY,
            font=ctk.CTkFont(size=Sizing.FONT_SM, weight="bold"),
            height=Sizing.BTN_HEIGHT,
            corner_radius=Sizing.BTN_RADIUS,
            **kwargs
        )


class InfoRow(ctk.CTkFrame):
    """A label-value pair row for information display."""

    def __init__(self, parent, label: str, value: str, value_color: str = None):
        super().__init__(parent, fg_color="transparent")

        ctk.CTkLabel(
            self,
            text=label,
            font=ctk.CTkFont(size=Sizing.FONT_SM),
            text_color=Theme.TEXT_MUTED,
            width=140
        ).pack(side="left")

        ctk.CTkLabel(
            self,
            text=value,
            font=ctk.CTkFont(size=Sizing.FONT_SM),
            text_color=value_color or Theme.TEXT_PRIMARY
        ).pack(side="left")


class ProgressModal(ctk.CTkToplevel):
    """Modal dialog showing cleanup progress."""

    def __init__(self, parent, title: str = "Processing..."):
        super().__init__(parent)

        self.title(title)
        self.geometry("400x200")
        self.resizable(False, False)
        self.configure(fg_color=Theme.BG_SURFACE)
        self.transient(parent)
        self.grab_set()

        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 400) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 200) // 2
        self.geometry(f"+{x}+{y}")

        # Content
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=30, pady=30)

        self._status_label = ctk.CTkLabel(
            inner,
            text="Initializing...",
            font=ctk.CTkFont(size=Sizing.FONT_MD),
            text_color=Theme.TEXT_PRIMARY
        )
        self._status_label.pack(pady=(0, 16))

        self._progress_bar = ctk.CTkProgressBar(
            inner,
            progress_color=Theme.ACCENT_PRIMARY,
            fg_color=Theme.BG_PRIMARY,
            height=10,
            corner_radius=5
        )
        self._progress_bar.pack(fill="x", pady=(0, 12))
        self._progress_bar.set(0)

        self._detail_label = ctk.CTkLabel(
            inner,
            text="",
            font=ctk.CTkFont(size=Sizing.FONT_XS),
            text_color=Theme.TEXT_MUTED
        )
        self._detail_label.pack()

    def update_progress(self, value: float, status: str = "", detail: str = ""):
        """Update progress bar and labels."""
        self._progress_bar.set(min(1.0, max(0.0, value)))
        if status:
            self._status_label.configure(text=status)
        if detail:
            self._detail_label.configure(text=detail)
        self.update()

    def complete(self, message: str = "Complete!"):
        """Show completion state."""
        self._progress_bar.set(1.0)
        self._status_label.configure(text=message, text_color=Theme.ACCENT_PRIMARY)
        self._detail_label.configure(text="")
        self.update()
