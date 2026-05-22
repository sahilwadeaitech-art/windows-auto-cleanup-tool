"""
Simple animation helpers using tkinter's after() scheduling.
Nothing fancy — just smooth progress bars and counting labels.
"""

import customtkinter as ctk
from typing import Callable


def fade_in(widget: ctk.CTkFrame, duration: int = 300, steps: int = 10, on_complete: Callable = None):
    """Fake fade-in by gradually revealing widget height."""
    interval = max(1, duration // steps)

    def step(current):
        if current >= steps:
            if on_complete:
                on_complete()
            return
        progress = (current + 1) / steps
        try:
            widget.configure(height=int(widget._desired_height * progress))
        except (AttributeError, Exception):
            pass
        widget.after(interval, lambda: step(current + 1))

    widget._desired_height = widget.winfo_reqheight() or 100
    step(0)


def animate_progress(progress_bar: ctk.CTkProgressBar, target: float, duration: int = 500, steps: int = 20, on_complete: Callable = None):
    """Smoothly move a progress bar to a target value."""
    interval = max(1, duration // steps)
    current_val = getattr(progress_bar, '_current_value', 0.0)
    step_delta = (target - current_val) / steps

    def step(current_step):
        if current_step >= steps:
            progress_bar.set(target)
            progress_bar._current_value = target
            if on_complete:
                on_complete()
            return
        new_val = current_val + (step_delta * (current_step + 1))
        progress_bar.set(max(0.0, min(1.0, new_val)))
        progress_bar.after(interval, lambda: step(current_step + 1))

    progress_bar._current_value = current_val
    step(0)


def smooth_counter(label: ctk.CTkLabel, start: int, end: int, duration: int = 800, format_fn: Callable = None):
    """Animate a number counting up in a label."""
    steps = min(30, abs(end - start))
    if steps == 0:
        return
    interval = max(1, duration // steps)
    step_size = (end - start) / steps

    def step(current_step):
        if current_step >= steps:
            display = format_fn(end) if format_fn else str(end)
            label.configure(text=display)
            return
        current_val = int(start + (step_size * (current_step + 1)))
        display = format_fn(current_val) if format_fn else str(current_val)
        label.configure(text=display)
        label.after(interval, lambda: step(current_step + 1))

    step(0)


def pulse_glow(widget: ctk.CTkFrame, color: str, duration: int = 1000, cycles: int = 2):
    """Subtle border pulse for highlighting active items."""
    half_duration = duration // 2
    steps = 10
    interval = half_duration // steps

    def glow_in(step_num, remaining_cycles):
        if step_num >= steps:
            glow_out(0, remaining_cycles)
            return
        try:
            widget.configure(border_width=2, border_color=color)
        except Exception:
            return
        widget.after(interval, lambda: glow_in(step_num + 1, remaining_cycles))

    def glow_out(step_num, remaining_cycles):
        if step_num >= steps:
            try:
                widget.configure(border_width=0)
            except Exception:
                pass
            if remaining_cycles > 1:
                widget.after(200, lambda: glow_in(0, remaining_cycles - 1))
            return
        widget.after(interval, lambda: glow_out(step_num + 1, remaining_cycles))

    glow_in(0, cycles)
