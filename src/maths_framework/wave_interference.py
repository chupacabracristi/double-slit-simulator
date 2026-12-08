#wave propagation, diffraction, and double-slit interference calculations

import math
from typing import List, Tuple
from src.maths_framework.complex_number import ComplexNumber


def wavenumber(wavelength: float) -> float:
    """compute angular wavenumber k = 2 * pi / wavelength (in rad/m)

    raises:
        valueError: if wavelength is not strictly positive
    """
    if wavelength <= 0:
        raise ValueError("Wavelength must be strictly positive.")
    return (2.0 * math.pi) / wavelength


def path_difference(
    slit_separation: float, screen_distance: float, screen_y: float
) -> float:
    """compute exact optical path difference delta_r = r2 - r1 at screen coordinate y

    args:
        slit_separation: Distance d between the two slits (in meters)
        screen_distance: Distance L from the barrier to the screen (in meters)
        screen_y: Vertical position y on the detection screen (in meters)

    returns:
        exact path difference r2 - r1 in meters

    raises:
        valueError: If slit_separation < 0 or screen_distance <= 0
    """
    if slit_separation < 0:
        raise ValueError("Slit separation cannot be negative.")
    if screen_distance <= 0:
        raise ValueError("Screen distance must be strictly positive.")

    half_d = slit_separation / 2.0
    r1 = math.hypot(screen_distance, screen_y - half_d)
    r2 = math.hypot(screen_distance, screen_y + half_d)
    return r2 - r1


def single_slit_envelope(
    slit_width: float, wavelength: float, screen_distance: float, screen_y: float
) -> float:
    """compute single-slit diffraction amplitude factor sin(beta) / beta

    raises:
        valueError: if slit_width, wavelength, or screen_distance is not positive
    """
    if slit_width <= 0 or wavelength <= 0 or screen_distance <= 0:
        raise ValueError("Slit width, wavelength, and screen distance must be positive.")

    sin_theta = screen_y / math.hypot(screen_distance, screen_y)
    beta = (math.pi * slit_width * sin_theta) / wavelength
    if math.isclose(beta, 0.0, abs_tol=1e-12):
        return 1.0
    return math.sin(beta) / beta


def slit_wave_phasors(
    wavelength: float,
    slit_separation: float,
    slit_width: float,
    screen_distance: float,
    screen_y: float,
) -> Tuple[ComplexNumber, ComplexNumber]:
    #return complex wave phasors (psi_1, psi_2) arriving from both slits at y
    k = wavenumber(wavelength)
    envelope = single_slit_envelope(slit_width, wavelength, screen_distance, screen_y)
    delta_r = path_difference(slit_separation, screen_distance, screen_y)

    psi_1 = ComplexNumber.from_polar(abs(envelope), 0.0 if envelope >= 0 else math.pi)
    phase_2 = (k * delta_r) + (0.0 if envelope >= 0 else math.pi)
    psi_2 = ComplexNumber.from_polar(abs(envelope), phase_2)
    return psi_1, psi_2


def compute_intensity(
    wavelength: float,
    slit_separation: float,
    slit_width: float,
    screen_distance: float,
    screen_y: float,
    observer_active: bool = False,
) -> float:
    """compute relative wave/particle intensity at vertical screen coordinate y

    when observer_active is false, coherent superposition |psi_1 + psi_2|^2 yields
    an interference pattern. when observer_active is true, which-path measurement
    collapses interference into an incoherent classical sum |psi_1|^2 + |psi_2|^2
    """
    psi_1, psi_2 = slit_wave_phasors(
        wavelength, slit_separation, slit_width, screen_distance, screen_y
    )
    if observer_active:
        return psi_1.magnitude_squared() + psi_2.magnitude_squared()

    total_psi = psi_1 + psi_2
    return total_psi.magnitude_squared()


def compute_screen_profile(
    wavelength: float,
    slit_separation: float,
    slit_width: float,
    screen_distance: float,
    screen_half_width: float,
    num_points: int,
    observer_active: bool = False,
) -> List[Tuple[float, float]]:
    """sample (y, intensity) across [-screen_half_width, +screen_half_width]

    Rraises:
        valueError: if screen_half_width <= 0 or num_points < 2
    """
    if screen_half_width <= 0:
        raise ValueError("Screen half-width must be strictly positive.")
    if num_points < 2:
        raise ValueError("Number of sample points must be at least 2.")

    step = (2.0 * screen_half_width) / (num_points - 1)
    profile: List[Tuple[float, float]] = []
    for idx in range(num_points):
        y_pos = -screen_half_width + idx * step
        intensity = compute_intensity(
            wavelength,
            slit_separation,
            slit_width,
            screen_distance,
            y_pos,
            observer_active=observer_active,
        )
        profile.append((y_pos, intensity))
    return profile


def normalize_intensities(intensities: List[float]) -> List[float]:
    """normalize a list of non-negative intensities into a probability distribution

    raises:
        valueError: if intensities is empty or sums to zero/negative
    """
    if not intensities:
        raise ValueError("Intensity list cannot be empty.")
    total = sum(intensities)
    if total <= 0:
        raise ValueError("Total intensity must be strictly positive.")
    return [val / total for val in intensities]
