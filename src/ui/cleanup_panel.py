"""
Cleanup panel - main cleaning interface.
Allows users to scan for junk files and execute cleanup operations.
"""

import customtkinter as ctk
import threading

from src.utils.constants import Theme, Sizing, CLEANUP_CATEGORIES
from src.utils.helpers import format_bytes, format_number
from src.utils.config import load_config
from src.cleanup.cleanup_manager import CleanupManager
from src.services.report_generator import ReportGenerator
from src.ui.components import SectionHeader, ActionButton, ProgressModal


class CleanupPanel(ctk.CTkScrollableFrame):
    """Scan and cleanup interface with category toggles and progress."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.cleanup_manager = CleanupManager()
        self.report_gen = ReportGenerator()
        self._scan_results = None
        self._category_vars = {}

        self._build()

    def _build(self):
        """Construct the cleanup panel layout."""
        # Header
        SectionHeader(self, title="System Cleanup", subtitle="Scan and remove unnecessary files").pack(
            fill="x", pady=(0, Sizing.GAP_LG)
        )

        # Action buttons row
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(fill="x", pady=(0, Sizing.GAP_LG))

        ActionButton(
            action_frame,
            text="🔍  Scan System",
            command=self._start_scan,
            style="primary",
            width=160
        ).pack(side="left", padx=(0, Sizing.GAP_SM))

        self._clean_btn = ActionButton(
            action_frame,
            text="🧹  Run Cleanup",
            command=self._start_cleanup,
            style="secondary",
            width=160
        )
        self._clean_btn.pack(side="left", padx=(0, Sizing.GAP_SM))

        # Results summary card
        self._results_card = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
        self._results_card.pack(fill="x", pady=(0, Sizing.GAP_LG))

        self._results_inner = ctk.CTkFrame(self._results_card, fg_color="transparent")
        self._results_inner.pack(fill="x", padx=Sizing.CARD_PADDING, pady=Sizing.CARD_PADDING)

        self._results_label = ctk.CTkLabel(
            self._results_inner,
            text="Run a scan to identify reclaimable space",
            font=ctk.CTkFont(size=Sizing.FONT_MD),
            text_color=Theme.TEXT_MUTED
        )
        self._results_label.pack(anchor="w")

        # Cleanup categories section
        SectionHeader(self, title="Categories", subtitle="Select which items to clean").pack(
            fill="x", pady=(0, Sizing.GAP_SM)
        )

        self._build_categories()

    def _build_categories(self):
        """Build the category toggle cards."""
        config = load_config()
        cleanup_settings = config.get("cleanup", {})

        for key, info in CLEANUP_CATEGORIES.items():
            card = ctk.CTkFrame(self, fg_color=Theme.BG_SURFACE, corner_radius=Sizing.CARD_RADIUS)
            card.pack(fill="x", pady=4)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="x", padx=16, pady=12)

            # Left side: icon, name, description
            left = ctk.CTkFrame(inner, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True)

            title_row = ctk.CTkFrame(left, fg_color="transparent")
            title_row.pack(fill="x")

            ctk.CTkLabel(
                title_row,
                text=f"{info['icon']}  {info['name']}",
                font=ctk.CTkFont(size=Sizing.FONT_MD, weight="bold"),
                text_color=Theme.TEXT_PRIMARY
            ).pack(side="left")

            # Risk badge
            risk = info["risk"]
            badge_color = Theme.ACCENT_PRIMARY if risk == "low" else Theme.WARNING
            ctk.CTkLabel(
                title_row,
                text=f"  {risk.upper()}",
                font=ctk.CTkFont(size=Sizing.FONT_XS),
                text_color=badge_color
            ).pack(side="left", padx=(8, 0))

            ctk.CTkLabel(
                left,
                text=info["description"],
                font=ctk.CTkFont(size=Sizing.FONT_XS),
                text_color=Theme.TEXT_MUTED
            ).pack(anchor="w", pady=(2, 0))

            # Right side: toggle
            var = ctk.BooleanVar(value=cleanup_settings.get(key, False))
            self._category_vars[key] = var

            toggle = ctk.CTkSwitch(
                inner,
                text="",
                variable=var,
                onvalue=True,
                offvalue=False,
                progress_color=Theme.ACCENT_PRIMARY,
                button_color=Theme.TEXT_PRIMARY,
                fg_color=Theme.BG_PRIMARY
            )
            toggle.pack(side="right")

    def _start_scan(self):
        """Run a system scan in a background thread."""
        self._results_label.configure(
            text="⏳ Scanning system...",
            text_color=Theme.ACCENT_SECONDARY
        )
        self.update()

        def scan_thread():
            results = self.cleanup_manager.scan_all()
            self.after(0, lambda: self._on_scan_complete(results))

        thread = threading.Thread(target=scan_thread, daemon=True)
        thread.start()

    def _on_scan_complete(self, results: dict):
        """Handle scan completion, update UI."""
        self._scan_results = results

        total_size = results.get("total_size", 0)
        total_files = results.get("total_files", 0)

        if total_size > 0:
            self._results_label.configure(
                text=f"✅ Found {format_bytes(total_size)} in {format_number(total_files)} files that can be cleaned",
                text_color=Theme.ACCENT_PRIMARY
            )
        else:
            self._results_label.configure(
                text="✨ System is clean! No significant junk found.",
                text_color=Theme.ACCENT_HIGHLIGHT
            )

    def _start_cleanup(self):
        """Execute cleanup with progress tracking."""
        # Get enabled categories
        enabled = [k for k, v in self._category_vars.items() if v.get()]

        if not enabled:
            self._results_label.configure(
                text="⚠️ No categories selected. Enable at least one to clean.",
                text_color=Theme.WARNING
            )
            return

        # Show progress modal
        modal = ProgressModal(self.winfo_toplevel(), title="Cleaning...")

        def cleanup_thread():
            def progress_cb(category, current, total, cat_idx, total_cats):
                overall = (cat_idx + (current / max(total, 1))) / total_cats
                cat_name = category.replace("_", " ").title()
                self.after(0, lambda: modal.update_progress(
                    overall,
                    status=f"Cleaning {cat_name}...",
                    detail=f"File {current}/{total}"
                ))

            results = self.cleanup_manager.run_cleanup(
                categories=enabled,
                progress_callback=progress_cb
            )

            self.after(0, lambda: self._on_cleanup_complete(results, modal))

        thread = threading.Thread(target=cleanup_thread, daemon=True)
        thread.start()

    def _on_cleanup_complete(self, results: dict, modal: ProgressModal):
        """Handle cleanup completion."""
        freed = results.get("total_freed", 0)
        files = results.get("total_files", 0)

        modal.complete(f"Done! Freed {format_bytes(freed)}")

        # Auto-close modal after a moment
        self.after(2000, modal.destroy)

        # Update results card
        self._results_label.configure(
            text=f"🎉 Cleaned {format_bytes(freed)} across {format_number(files)} files",
            text_color=Theme.ACCENT_PRIMARY
        )

        # Generate report
        config = load_config()
        if config.get("preferences", {}).get("generate_reports", True):
            self.report_gen.generate_cleanup_report(results)

    def refresh(self):
        """Called when navigating to this panel."""
        pass
