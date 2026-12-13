"""Interactive Tkinter canvas rendering the double-slit apparatus and I(y) graph."""

import tkinter as tk
from typing import List, Optional, Tuple

from src.services.simulation_service import SimulationResult

BG_DARK = (18, 22, 31)
BG_PANEL = (24, 30, 44)
BG_STRIP = (10, 13, 19)


def wavelength_to_rgb(wavelength_m: float) -> Tuple[int, int, int]:
    """Map wavelength in meters to an approximate RGB color."""
    nm = wavelength_m * 1e9
    if nm < 380.0:
        return (110, 225, 255)
    if nm < 440.0:
        r, g, b = -(nm - 440.0) / 60.0, 0.0, 1.0
    elif nm < 490.0:
        r, g, b = 0.0, (nm - 440.0) / 50.0, 1.0
    elif nm < 510.0:
        r, g, b = 0.0, 1.0, -(nm - 510.0) / 20.0
    elif nm < 580.0:
        r, g, b = (nm - 510.0) / 70.0, 1.0, 0.0
    elif nm < 645.0:
        r, g, b = 1.0, -(nm - 645.0) / 65.0, 0.0
    elif nm <= 780.0:
        r, g, b = 1.0, 0.0, 0.0
    else:
        return (255, 90, 90)
    return (int(r * 255), int(g * 255), int(b * 255))


def blend_hex(fg: Tuple[int, int, int], bg: Tuple[int, int, int], alpha: float) -> str:
    """Alpha-blend an RGB foreground over a background into a #rrggbb hex string."""
    a = max(0.0, min(1.0, alpha))
    r = int(fg[0] * a + bg[0] * (1.0 - a))
    g = int(fg[1] * a + bg[1] * (1.0 - a))
    b = int(fg[2] * a + bg[2] * (1.0 - a))
    return f"#{r:02x}{g:02x}{b:02x}"


class SimulationCanvas(tk.Canvas):
    """Dual-panel canvas: optical bench + screen (left) and intensity graph (right)."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, bg="#12161f", highlightthickness=0, width=820, height=560)
        self._result: Optional[SimulationResult] = None
        self._overlay: Optional[SimulationResult] = None
        self._view_mode: str = "Combined"
        self._visible_particles: int = 0
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_simulation_data(
        self,
        result: SimulationResult,
        overlay: Optional[SimulationResult],
        view_mode: str,
        visible_particles: int,
    ) -> None:
        """Update rendered simulation results and trigger a redraw."""
        self._result = result
        self._overlay = overlay
        self._view_mode = view_mode
        self._visible_particles = min(visible_particles, len(result.particle_hits))
        self.redraw()

    def set_visible_particles(self, count: int) -> None:
        """Update visible particle count during particle-by-particle animation."""
        if self._result is None:
            return
        self._visible_particles = max(0, min(count, len(self._result.particle_hits)))
        self.redraw()

    def redraw(self) -> None:
        """Render both visual panels onto the canvas."""
        self.delete("all")
        if self._result is None:
            return
        w = max(self.winfo_width(), 800)
        h = max(self.winfo_height(), 540)
        split_x = int(w * 0.47)
        self._draw_apparatus(14, 14, split_x - 8, h - 14)
        self._draw_graph(split_x + 8, 14, w - 14, h - 14)

    def _draw_apparatus(self, x0: float, y0: float, x1: float, y1: float) -> None:
        assert self._result is not None
        params = self._result.parameters
        rgb = wavelength_to_rgb(params.wavelength)
        beam_hex = blend_hex(rgb, BG_PANEL, 1.0)

        self.create_rectangle(x0, y0, x1, y1, fill="#181e2c", outline="#2c3548", width=1.5)
        self.create_text(
            x0 + 12, y0 + 18, anchor="w", fill="#dce4f2",
            font=("Helvetica", 12, "bold"), text="Optical Bench & Detection Screen",
        )

        cy = (y0 + y1) / 2.0 + 10
        src_x = x0 + 36
        barrier_x = x0 + (x1 - x0) * 0.44
        screen_x = x1 - 76
        s_top, s_bot = y0 + 48, y1 - 36
        s_h = s_bot - s_top

        # Incident beam cone and emitter
        self.create_polygon(
            src_x + 16, cy, barrier_x, cy - 58, barrier_x, cy + 58,
            fill=blend_hex(rgb, BG_PANEL, 0.22), outline="",
        )
        self.create_rectangle(src_x - 18, cy - 16, src_x + 16, cy + 16, fill="#39465e", outline="#5a6b8a")
        self.create_oval(src_x + 9, cy - 5, src_x + 19, cy + 5, fill=beam_hex, outline="")

        # Double-slit barrier
        gap = max(16.0, min(52.0, (params.slit_separation / 4e-4) * 30.0))
        slit_px = max(4.0, min(12.0, (params.slit_width / params.slit_separation) * gap * 0.8))
        for ya, yb in (
            (s_top, cy - gap / 2 - slit_px / 2),
            (cy - gap / 2 + slit_px / 2, cy + gap / 2 - slit_px / 2),
            (cy + gap / 2 + slit_px / 2, s_bot),
        ):
            self.create_line(barrier_x, ya, barrier_x, yb, fill="#8b9bb4", width=5)

        # Diffracted wave arcs
        if self._view_mode != "Particles Only":
            arc_color = blend_hex(rgb, BG_PANEL, 0.48)
            for slit_y in (cy - gap / 2, cy + gap / 2):
                for rad in range(22, int(screen_x - barrier_x), 24):
                    self.create_arc(
                        barrier_x - rad, slit_y - rad, barrier_x + rad, slit_y + rad,
                        start=-55, extent=110, style=tk.ARC, outline=arc_color, width=1.2,
                    )

        # Observer detector indicator
        if params.observer_active:
            self.create_rectangle(
                barrier_x - 44, s_top + 4, barrier_x + 56, s_top + 26,
                fill="#401b22", outline="#ff5c5c", width=1.5,
            )
            self.create_text(
                barrier_x + 6, s_top + 15, fill="#ff9b9b",
                font=("Helvetica", 9, "bold"), text="OBSERVER ON",
            )

        # Detection screen strip
        strip_w = 56.0
        self.create_rectangle(screen_x, s_top, screen_x + strip_w, s_bot, fill="#0a0d13", outline="#4c5a75")
        max_i = max(self._result.max_intensity, 1e-12)
        half_w = params.screen_half_width

        if self._view_mode in ("Combined", "Wave Only"):
            n = len(self._result.screen_y)
            step_px = max(1.5, s_h / max(1, n - 1))
            for y_val, inten in zip(self._result.screen_y, self._result.intensities):
                norm = max(0.0, min(1.0, inten / max_i))
                py = s_top + (1.0 - (y_val + half_w) / (2.0 * half_w)) * s_h
                col = blend_hex(rgb, BG_STRIP, norm ** 0.72)
                self.create_rectangle(screen_x + 1, py, screen_x + strip_w - 1, py + step_px, fill=col, outline="")

        if self._view_mode in ("Combined", "Particles Only"):
            for idx in range(self._visible_particles):
                hit_y = self._result.particle_hits[idx]
                py = s_top + (1.0 - (hit_y + half_w) / (2.0 * half_w)) * s_h
                px = screen_x + 6 + ((idx * 37) % int(strip_w - 12))
                self.create_oval(px - 1.5, py - 1.5, px + 1.5, py + 1.5, fill="#ffffff", outline="")

        self.create_text(
            x0 + 12, y1 - 16, anchor="w", fill="#9aa8c2", font=("Helvetica", 10),
            text=f"Particles detected: {self._visible_particles} / {params.num_particles}",
        )

    def _draw_graph(self, x0: float, y0: float, x1: float, y1: float) -> None:
        assert self._result is not None
        params = self._result.parameters
        rgb = wavelength_to_rgb(params.wavelength)
        line_hex = blend_hex(rgb, BG_PANEL, 1.0)

        self.create_rectangle(x0, y0, x1, y1, fill="#181e2c", outline="#2c3548", width=1.5)
        fringe_mm = self._result.fringe_spacing * 1e3
        mode_tag = "Observer ON (Classical)" if params.observer_active else "Wave Interference"
        self.create_text(
            x0 + 12, y0 + 18, anchor="w", fill="#dce4f2", font=("Helvetica", 12, "bold"),
            text=f"Intensity I(y) — {mode_tag}  |  Δy = {fringe_mm:.3f} mm",
        )

        px0, py0, px1, py1 = x0 + 48, y0 + 44, x1 - 20, y1 - 42
        pw, ph = px1 - px0, py1 - py0
        self.create_rectangle(px0, py0, px1, py1, fill="#0f131b", outline="#364156")

        half_w = params.screen_half_width
        max_y = 4.2

        def to_px(y_m: float, inten: float) -> Tuple[float, float]:
            return (
                px0 + ((y_m + half_w) / (2.0 * half_w)) * pw,
                py1 - (inten / max_y) * ph,
            )

        # Horizontal reference grid lines
        for tick in (0.0, 2.0, 4.0):
            _, ty = to_px(0.0, tick)
            self.create_line(px0, ty, px1, ty, fill="#1f2738", dash=(3, 3))
            self.create_text(px0 - 8, ty, anchor="e", fill="#9aa8c2", font=("Helvetica", 9), text=f"{tick:.1f}")

        # Particle histogram bars
        if self._view_mode in ("Combined", "Particles Only") and self._visible_particles > 0:
            bins = 50
            counts = [0] * bins
            for hit in self._result.particle_hits[: self._visible_particles]:
                idx = max(0, min(bins - 1, int(((hit + half_w) / (2.0 * half_w)) * bins)))
                counts[idx] += 1
            peak = max(counts) or 1
            bar_w = pw / bins
            bar_col = blend_hex(rgb, (15, 19, 27), 0.38)
            for idx, cnt in enumerate(counts):
                bh = (cnt / peak) * (self._result.max_intensity / max_y) * ph
                self.create_rectangle(px0 + idx * bar_w, py1 - bh, px0 + (idx + 1) * bar_w - 1, py1, fill=bar_col, outline="")

        # Optional comparison overlay curve
        if self._overlay is not None:
            pts: List[float] = []
            for yv, iv in zip(self._overlay.screen_y, self._overlay.intensities):
                pts.extend(to_px(yv, iv))
            if len(pts) >= 4:
                self.create_line(*pts, fill="#ff9f43", width=1.8, dash=(6, 4))

        # Primary theoretical curve
        if self._view_mode in ("Combined", "Wave Only"):
            pts = []
            for yv, iv in zip(self._result.screen_y, self._result.intensities):
                pts.extend(to_px(yv, iv))
            if len(pts) >= 4:
                self.create_line(*pts, fill=line_hex, width=2.2, smooth=False)

        self.create_text(
            (px0 + px1) / 2.0, py1 + 20, fill="#9aa8c2", font=("Helvetica", 10),
            text=f"Screen Position y: [{-half_w*1e3:.2f} mm   ...   0   ...   +{half_w*1e3:.2f} mm]",
        )
