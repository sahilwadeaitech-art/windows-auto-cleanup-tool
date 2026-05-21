"""
Smooth animation utilities for UI transitions.
Uses tkinter's after() method for non-blocking animations.
"""

import customtkinter as ctk
from typing import Callable


def fade_in(widget: ctk.CTkFrame, duration: int = 300, steps: int = 10, on_complete: Callable = None):
    """
    Simulate a fade-in effect by gradually adjusting widget appearance.
    Since tkinter doesn't support true opacity, we animate positioning/size.

    Args:
        widget: The widget to animate
        duration: Total animation time in ms
        steps: Number of intermediate frames
        on_complete: Callback when animation finishes
    """
    interval = max(1, duration // steps)

    def step(current):
        if current >= steps:
            if on_complete:
                on_complete()
            return

        # Gradually reveal widget height
        progress = (current + 1) / steps
        try:
            widget.configure(height=int(widget._desired_height * progress))
        except (AttributeError, Exception):
            pass

        widget.after(interval, lambda: step(current + 1))

    # Store original height
    widget._desired_height = widget.winfo_reqheight() or 100
    step(0)


def animate_progress(progress_bar: ctk.CTkProgressBar, target: float,
                     duration: int = 500, steps: int = 20, on_complete: Callable = None):
    """
    Smoothly animate a progress bar from its current value to a target.

    Args:
        progress_bar: CTkProgressBar widget
        target: Target value between 0.0 and 1.0
        duration: Animation duration in ms
        steps: Number of animation frames
        on_complete: Callback on completion
    """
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


def smooth_counter(label: ctk.CTkLabel, start: int, end: int,
                   duration: int = 800, format_fn: Callable = None):
    """
    Animate a number counting up/down in a label widget.
    Great for stat cards that update dynamically.

    Args:
        label: CTkLabel to update
        start: Starting number
        end: Target number
        duration: Animation time in ms
        format_fn: Optional formatting function (e.g., format_bytes)
    """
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
    """
    Create a subtle pulsing glow effect on a frame's border.
    Used for highlighting active cleanup indicators.

    Args:
        widget: Frame widget to pulse
        color: Glow color hex string
        duration: Full pulse cycle duration in ms
        cycles: Number of pulse repetitions
    """
    half_duration = duration // 2
    steps = 10
    interval = half_duration // steps

    original_color = widget.cget("border_color") if hasattr(widget, 'cget') else None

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
