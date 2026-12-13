"""Main interactive desktop window for the Double-Slit Experiment Simulator."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional, Tuple

from src.gui.canvas_widget import SimulationCanvas
from src.services.simulation_service import DoubleSlitService, SimulationResult
from src.validators.simulation_validator import ValidationError


class MainWindow(tk.Tk):
    """Top-level Tkinter window cleanly decoupled from physics and validation layers."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Double-Slit Experiment Simulator — Wave/Particle Duality")
        self.geometry("1200x660")
        self.minsize(1040, 580)

        self._service = DoubleSlitService()
        self._current_result: Optional[SimulationResult] = None
        self._animated_count = 0
        self._anim_job: Optional[str] = None
        self._updating_ui = False

        self._build_ui()
        self._load_selected_preset()

        # Bring window cleanly to front on macOS
        self.lift()
        self.attributes("-topmost", True)
        self.after(200, lambda: self.attributes("-topmost", False))

    def _build_ui(self) -> None:
        root_frame = ttk.Frame(self, padding=10)
        root_frame.pack(fill=tk.BOTH, expand=True)

        # Left control column
        ctrl = ttk.Frame(root_frame, width=330)
        ctrl.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        ctrl.pack_propagate(False)

        # Setup section
        setup_box = ttk.LabelFrame(ctrl, text="Experiment Setup", padding=8)
        setup_box.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(setup_box, text="Preset:").pack(anchor="w")
        preset_names = list(self._service.get_presets().keys())
        self._preset_var = tk.StringVar(value=preset_names[0])
        preset_cb = ttk.Combobox(setup_box, textvariable=self._preset_var, values=preset_names, state="readonly")
        preset_cb.pack(fill=tk.X, pady=(2, 6))
        preset_cb.bind("<<ComboboxSelected>>", lambda _e: self._load_selected_preset())

        ttk.Label(setup_box, text="View Mode:").pack(anchor="w")
        self._view_var = tk.StringVar(value="Combined")
        view_cb = ttk.Combobox(
            setup_box, textvariable=self._view_var,
            values=["Combined", "Wave Only", "Particles Only"], state="readonly",
        )
        view_cb.pack(fill=tk.X, pady=(2, 2))
        view_cb.bind("<<ComboboxSelected>>", lambda _e: self._run_simulation())

        # Physical parameters section
        param_box = ttk.LabelFrame(ctrl, text="Physical Parameters (SI Units)", padding=8)
        param_box.pack(fill=tk.X, pady=(0, 8))

        self._wl_var, self._wl_scale = self._add_param(
            param_box, "Wavelength λ (m):", 380, 750, 633, lambda v: f"{v * 1e-9:.3e}"
        )
        self._sep_var, self._sep_scale = self._add_param(
            param_box, "Slit Separation d (m):", 50, 500, 200, lambda v: f"{v * 1e-6:.3e}"
        )
        self._width_var, self._width_scale = self._add_param(
            param_box, "Slit Width a (m):", 5, 100, 20, lambda v: f"{v * 1e-6:.3e}"
        )
        self._dist_var, self._dist_scale = self._add_param(
            param_box, "Screen Distance L (m):", 5, 50, 15, lambda v: f"{v / 10.0:.2f}"
        )
        self._halfw_var, self._halfw_scale = self._add_param(
            param_box, "Screen Half-Width (m):", 5, 80, 25, lambda v: f"{v * 1e-3:.4f}"
        )
        self._part_var, self._part_scale = self._add_param(
            param_box, "Particles Count:", 100, 5000, 1200, lambda v: str(v)
        )

        # Quantum options
        q_box = ttk.LabelFrame(ctrl, text="Quantum Measurement", padding=8)
        q_box.pack(fill=tk.X, pady=(0, 8))

        self._observer_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            q_box, text="Activate Which-Path Observer (Collapse)",
            variable=self._observer_var, command=self._run_simulation,
        ).pack(anchor="w", pady=2)

        self._compare_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            q_box, text="Overlay Classical / Wave Comparison",
            variable=self._compare_var, command=self._run_simulation,
        ).pack(anchor="w", pady=2)

        # Action buttons
        ttk.Button(ctrl, text="Run / Validate Parameters", command=self._run_simulation).pack(fill=tk.X, pady=3)
        ttk.Button(ctrl, text="Animate Particle-by-Particle", command=self._start_animation).pack(fill=tk.X, pady=3)
        ttk.Button(ctrl, text="Reset Selected Preset", command=self._load_selected_preset).pack(fill=tk.X, pady=3)

        # Right visualization canvas
        self._canvas = SimulationCanvas(root_frame)
        self._canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def _add_param(
        self,
        parent: ttk.Frame,
        label: str,
        s_min: int,
        s_max: int,
        s_init: int,
        fmt_fn: Callable[[int], str],
    ) -> Tuple[tk.StringVar, ttk.Scale]:
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, pady=(2, 0))
        ttk.Label(row, text=label).pack(side=tk.LEFT)
        var = tk.StringVar(value=fmt_fn(s_init))
        entry = ttk.Entry(row, textvariable=var, width=12)
        entry.pack(side=tk.RIGHT)
        entry.bind("<Return>", lambda _e: self._run_simulation())

        def on_slide(val_str: str) -> None:
            if self._updating_ui:
                return
            var.set(fmt_fn(int(round(float(val_str)))))
            self._run_simulation()

        scale = ttk.Scale(parent, from_=s_min, to=s_max, value=s_init, command=on_slide)
        scale.pack(fill=tk.X, pady=(0, 4))
        return var, scale

    def _load_selected_preset(self) -> None:
        preset = self._service.get_preset(self._preset_var.get())
        self._updating_ui = True
        try:
            self._wl_var.set(f"{preset['wavelength']:.3e}")
            self._sep_var.set(f"{preset['slit_separation']:.3e}")
            self._width_var.set(f"{preset['slit_width']:.3e}")
            self._dist_var.set(f"{preset['screen_distance']:.2f}")
            self._halfw_var.set(f"{preset['screen_half_width']:.4g}")

            for scale, raw_val, lo, hi in (
                (self._wl_scale, preset["wavelength"] * 1e9, 380, 750),
                (self._sep_scale, preset["slit_separation"] * 1e6, 50, 500),
                (self._width_scale, preset["slit_width"] * 1e6, 5, 100),
                (self._dist_scale, preset["screen_distance"] * 10, 5, 50),
                (self._halfw_scale, preset["screen_half_width"] * 1e3, 5, 80),
            ):
                scale.set(max(lo, min(hi, raw_val)))
        finally:
            self._updating_ui = False
        self._run_simulation()

    def _stop_animation(self) -> None:
        if self._anim_job is not None:
            self.after_cancel(self._anim_job)
            self._anim_job = None

    def _run_simulation(self) -> None:
        self._stop_animation()
        try:
            if self._compare_var.get():
                wave_res, obs_res = self._service.compare_wave_and_observer(
                    wavelength=self._wl_var.get(),
                    slit_separation=self._sep_var.get(),
                    slit_width=self._width_var.get(),
                    screen_distance=self._dist_var.get(),
                    screen_half_width=self._halfw_var.get(),
                    num_points=450,
                    num_particles=self._part_var.get(),
                )
                primary, overlay = (obs_res, wave_res) if self._observer_var.get() else (wave_res, obs_res)
            else:
                primary = self._service.run_simulation(
                    wavelength=self._wl_var.get(),
                    slit_separation=self._sep_var.get(),
                    slit_width=self._width_var.get(),
                    screen_distance=self._dist_var.get(),
                    screen_half_width=self._halfw_var.get(),
                    num_points=450,
                    num_particles=self._part_var.get(),
                    observer_active=self._observer_var.get(),
                )
                overlay = None
        except ValidationError as exc:
            messagebox.showwarning("Invalid Input Parameter", str(exc))
            return

        self._current_result = primary
        self._animated_count = len(primary.particle_hits)
        self._canvas.set_simulation_data(primary, overlay, self._view_var.get(), self._animated_count)

    def _start_animation(self) -> None:
        self._run_simulation()
        if self._current_result is None:
            return
        if self._view_var.get() == "Wave Only":
            self._view_var.set("Combined")
            self._run_simulation()
        self._animated_count = 0
        self._canvas.set_visible_particles(0)
        self._advance_animation()

    def _advance_animation(self) -> None:
        if self._current_result is None:
            return
        total = len(self._current_result.particle_hits)
        step = max(5, total // 80)
        self._animated_count = min(total, self._animated_count + step)
        self._canvas.set_visible_particles(self._animated_count)
        if self._animated_count < total:
            self._anim_job = self.after(25, self._advance_animation)
        else:
            self._anim_job = None
