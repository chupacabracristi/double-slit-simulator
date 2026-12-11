"""Business logic and simulation engine for the Double-Slit Experiment Simulator."""

from bisect import bisect_left
from dataclasses import dataclass
import random
from typing import Any, Dict, List, Optional, Tuple

from src.maths_framework.wave_interference import (
    compute_screen_profile,
    normalize_intensities,
)
from src.validators.simulation_validator import (
    SimulationParameters,
    SimulationValidator,
)


@dataclass(frozen=True)
class SimulationResult:
    """Immutable result bundle containing wave profile and sampled particle hits."""

    parameters: SimulationParameters
    screen_y: List[float]
    intensities: List[float]
    probabilities: List[float]
    particle_hits: List[float]
    max_intensity: float
    fringe_spacing: float


PRESETS: Dict[str, Dict[str, float]] = {
    "Red He-Ne Laser (632.8 nm)": {
        "wavelength": 632.8e-9,
        "slit_separation": 2.0e-4,
        "slit_width": 2.0e-5,
        "screen_distance": 1.5,
        "screen_half_width": 0.025,
    },
    "Green Diode Laser (532 nm)": {
        "wavelength": 532.0e-9,
        "slit_separation": 2.0e-4,
        "slit_width": 2.0e-5,
        "screen_distance": 1.5,
        "screen_half_width": 0.025,
    },
    "Violet Laser (405 nm)": {
        "wavelength": 405.0e-9,
        "slit_separation": 2.0e-4,
        "slit_width": 2.0e-5,
        "screen_distance": 1.5,
        "screen_half_width": 0.025,
    },
    "Electron Beam (de Broglie 50 pm)": {
        "wavelength": 5.0e-11,
        "slit_separation": 1.0e-6,
        "slit_width": 1.0e-7,
        "screen_distance": 1.0,
        "screen_half_width": 3.0e-4,
    },
}


class DoubleSlitService:
    """Orchestrates validation, wave physics, and Monte Carlo particle detection."""

    @staticmethod
    def get_presets() -> Dict[str, Dict[str, float]]:
        """Return a copy of all available physical experiment presets."""
        return {name: dict(values) for name, values in PRESETS.items()}

    @staticmethod
    def get_preset(name: str) -> Dict[str, float]:
        """Return parameter dictionary for a named preset.

        Raises:
            KeyError: If the preset name does not exist.
        """
        if name not in PRESETS:
            raise KeyError(f"Unknown simulation preset: {name!r}")
        return dict(PRESETS[name])

    @staticmethod
    def compute_fringe_spacing(params: SimulationParameters) -> float:
        """Compute theoretical bright-fringe spacing delta_y = (lambda * L) / d."""
        return (params.wavelength * params.screen_distance) / params.slit_separation

    @staticmethod
    def sample_particles(
        screen_y: List[float],
        probabilities: List[float],
        count: int,
        seed: Optional[int] = None,
    ) -> List[float]:
        """Sample particle detection positions on the screen using inverse-CDF sampling.

        Raises:
            ValueError: If inputs are empty/mismatched or count < 1.
        """
        if not screen_y or len(screen_y) != len(probabilities):
            raise ValueError(
                "screen_y and probabilities must be non-empty and of equal length."
            )
        if count < 1:
            raise ValueError("Particle count must be at least 1.")

        rng = random.Random(seed)
        cdf: List[float] = []
        running_total = 0.0
        for prob in probabilities:
            running_total += prob
            cdf.append(running_total)
        cdf[-1] = 1.0

        hits: List[float] = []
        for _ in range(count):
            idx = bisect_left(cdf, rng.random())
            hits.append(screen_y[idx])
        return hits

    def run_simulation(
        self,
        wavelength: Any,
        slit_separation: Any,
        slit_width: Any,
        screen_distance: Any,
        screen_half_width: Any,
        num_points: Any = 500,
        num_particles: Any = 1000,
        observer_active: Any = False,
        seed: Optional[int] = None,
    ) -> SimulationResult:
        """Validate inputs and compute both wave intensity profile and particle hits."""
        params = SimulationValidator.validate_parameters(
            wavelength=wavelength,
            slit_separation=slit_separation,
            slit_width=slit_width,
            screen_distance=screen_distance,
            screen_half_width=screen_half_width,
            num_points=num_points,
            num_particles=num_particles,
            observer_active=observer_active,
        )

        profile = compute_screen_profile(
            wavelength=params.wavelength,
            slit_separation=params.slit_separation,
            slit_width=params.slit_width,
            screen_distance=params.screen_distance,
            screen_half_width=params.screen_half_width,
            num_points=params.num_points,
            observer_active=params.observer_active,
        )

        screen_y = [point[0] for point in profile]
        intensities = [point[1] for point in profile]
        probabilities = normalize_intensities(intensities)
        particle_hits = self.sample_particles(
            screen_y, probabilities, params.num_particles, seed=seed
        )

        return SimulationResult(
            parameters=params,
            screen_y=screen_y,
            intensities=intensities,
            probabilities=probabilities,
            particle_hits=particle_hits,
            max_intensity=max(intensities),
            fringe_spacing=self.compute_fringe_spacing(params),
        )

    def compare_wave_and_observer(
        self,
        wavelength: Any,
        slit_separation: Any,
        slit_width: Any,
        screen_distance: Any,
        screen_half_width: Any,
        num_points: Any = 500,
        num_particles: Any = 1000,
        seed: Optional[int] = None,
    ) -> Tuple[SimulationResult, SimulationResult]:
        """Run paired simulations with observer OFF (wave) and ON (classical collapse)."""
        wave_result = self.run_simulation(
            wavelength=wavelength,
            slit_separation=slit_separation,
            slit_width=slit_width,
            screen_distance=screen_distance,
            screen_half_width=screen_half_width,
            num_points=num_points,
            num_particles=num_particles,
            observer_active=False,
            seed=seed,
        )
        observer_result = self.run_simulation(
            wavelength=wavelength,
            slit_separation=slit_separation,
            slit_width=slit_width,
            screen_distance=screen_distance,
            screen_half_width=screen_half_width,
            num_points=num_points,
            num_particles=num_particles,
            observer_active=True,
            seed=seed,
        )
        return wave_result, observer_result
