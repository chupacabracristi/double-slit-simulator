"""Input validation layer for the Double-Slit Experiment Simulator."""

from dataclasses import dataclass
import math
from typing import Any


class ValidationError(ValueError):
    """Raised when simulation input parameters fail validation."""


@dataclass(frozen=True)
class SimulationParameters:
    """Validated, immutable parameter bundle for a double-slit simulation."""

    wavelength: float
    slit_separation: float
    slit_width: float
    screen_distance: float
    screen_half_width: float
    num_points: int = 500
    num_particles: int = 1000
    observer_active: bool = False


class SimulationValidator:
    """Validates raw user inputs before they reach the services or maths layers."""

    MIN_WAVELENGTH = 1e-12
    MAX_WAVELENGTH = 1e-3
    MIN_SLIT_SEPARATION = 1e-9
    MAX_SLIT_SEPARATION = 1.0
    MIN_SCREEN_DISTANCE = 1e-2
    MAX_SCREEN_DISTANCE = 100.0
    MIN_SCREEN_HALF_WIDTH = 1e-4
    MAX_SCREEN_HALF_WIDTH = 10.0
    MIN_POINTS = 50
    MAX_POINTS = 5000
    MIN_PARTICLES = 1
    MAX_PARTICLES = 100000

    @staticmethod
    def _parse_finite_float(value: Any, name: str) -> float:
        """Parse a value into a finite float, rejecting booleans, NaN, and infinity."""
        if isinstance(value, bool):
            raise ValidationError(f"{name} must be a number, not a boolean.")
        try:
            parsed = float(value)
        except (TypeError, ValueError) as exc:
            raise ValidationError(f"{name} must be a valid number.") from exc
        if not math.isfinite(parsed):
            raise ValidationError(f"{name} must be a finite number.")
        return parsed

    @staticmethod
    def _parse_int(value: Any, name: str) -> int:
        """Parse a value into an integer, rejecting booleans and non-integer floats."""
        if isinstance(value, bool):
            raise ValidationError(f"{name} must be an integer, not a boolean.")
        if isinstance(value, float):
            if not math.isfinite(value) or not value.is_integer():
                raise ValidationError(f"{name} must be an exact integer.")
            return int(value)
        if isinstance(value, int):
            return value
        if isinstance(value, str):
            try:
                return int(value.strip())
            except ValueError as exc:
                raise ValidationError(f"{name} must be a valid integer.") from exc
        raise ValidationError(f"{name} must be a valid integer.")

    @classmethod
    def validate_parameters(
        cls,
        wavelength: Any,
        slit_separation: Any,
        slit_width: Any,
        screen_distance: Any,
        screen_half_width: Any,
        num_points: Any = 500,
        num_particles: Any = 1000,
        observer_active: Any = False,
    ) -> SimulationParameters:
        """Validate all simulation parameters and return a SimulationParameters object."""
        wl = cls._parse_finite_float(wavelength, "Wavelength")
        if not (cls.MIN_WAVELENGTH <= wl <= cls.MAX_WAVELENGTH):
            raise ValidationError(
                f"Wavelength must be between {cls.MIN_WAVELENGTH} and {cls.MAX_WAVELENGTH} m."
            )

        sep = cls._parse_finite_float(slit_separation, "Slit separation")
        if not (cls.MIN_SLIT_SEPARATION <= sep <= cls.MAX_SLIT_SEPARATION):
            raise ValidationError(
                f"Slit separation must be between {cls.MIN_SLIT_SEPARATION} and {cls.MAX_SLIT_SEPARATION} m."
            )

        width = cls._parse_finite_float(slit_width, "Slit width")
        if width <= 0:
            raise ValidationError("Slit width must be strictly positive.")
        if width >= sep:
            raise ValidationError(
                "Slit width must be strictly smaller than slit separation."
            )

        dist = cls._parse_finite_float(screen_distance, "Screen distance")
        if not (cls.MIN_SCREEN_DISTANCE <= dist <= cls.MAX_SCREEN_DISTANCE):
            raise ValidationError(
                f"Screen distance must be between {cls.MIN_SCREEN_DISTANCE} and {cls.MAX_SCREEN_DISTANCE} m."
            )

        half_w = cls._parse_finite_float(screen_half_width, "Screen half-width")
        if not (cls.MIN_SCREEN_HALF_WIDTH <= half_w <= cls.MAX_SCREEN_HALF_WIDTH):
            raise ValidationError(
                f"Screen half-width must be between {cls.MIN_SCREEN_HALF_WIDTH} and {cls.MAX_SCREEN_HALF_WIDTH} m."
            )

        pts = cls._parse_int(num_points, "Number of points")
        if not (cls.MIN_POINTS <= pts <= cls.MAX_POINTS):
            raise ValidationError(
                f"Number of points must be between {cls.MIN_POINTS} and {cls.MAX_POINTS}."
            )

        particles = cls._parse_int(num_particles, "Number of particles")
        if not (cls.MIN_PARTICLES <= particles <= cls.MAX_PARTICLES):
            raise ValidationError(
                f"Number of particles must be between {cls.MIN_PARTICLES} and {cls.MAX_PARTICLES}."
            )

        if not isinstance(observer_active, bool):
            raise ValidationError("Observer flag must be a boolean.")

        return SimulationParameters(
            wavelength=wl,
            slit_separation=sep,
            slit_width=width,
            screen_distance=dist,
            screen_half_width=half_w,
            num_points=pts,
            num_particles=particles,
            observer_active=observer_active,
        )
