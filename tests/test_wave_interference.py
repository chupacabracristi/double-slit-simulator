#unit tests for double-slit wave interference calculations

import math
import pytest
from src.maths_framework.wave_interference import (
    wavenumber,
    path_difference,
    single_slit_envelope,
    compute_intensity,
    compute_screen_profile,
    normalize_intensities,
)


def test_wavenumber() -> None:
    assert math.isclose(wavenumber(500e-9), (2.0 * math.pi) / 500e-9)
    with pytest.raises(ValueError):
        wavenumber(0.0)
    with pytest.raises(ValueError):
        wavenumber(-1e-7)


def test_path_difference() -> None:
    #at the center of the screen (y = 0), path difference must be 0
    assert math.isclose(path_difference(1e-4, 1.0, 0.0), 0.0)
    #off-center path difference must be non-zero and symmetric in magnitude
    diff_pos = path_difference(1e-4, 1.0, 0.01)
    diff_neg = path_difference(1e-4, 1.0, -0.01)
    assert diff_pos > 0
    assert math.isclose(diff_pos, -diff_neg)

    with pytest.raises(ValueError):
        path_difference(-1e-4, 1.0, 0.0)
    with pytest.raises(ValueError):
        path_difference(1e-4, 0.0, 0.0)


def test_single_slit_envelope() -> None:
    #central maximum at y = 0 gives envelope = 1.0
    assert math.isclose(single_slit_envelope(2e-5, 500e-9, 1.0, 0.0), 1.0)
    #off-center value lies in [-1, 1] and can become negative past first minimum
    env_far = single_slit_envelope(2e-5, 500e-9, 1.0, 0.03)
    assert env_far < 0.0

    with pytest.raises(ValueError):
        single_slit_envelope(0.0, 500e-9, 1.0, 0.0)


def test_compute_intensity_wave_vs_observer() -> None:
    wavelength = 500e-9
    slit_sep = 1e-4
    slit_width = 1e-5
    distance = 1.0

    #at central bright fringe (y = 0):
    #wave mode: |1 + 1|^2 = 4.0 (constructve interference)
    #observer mode: |1|^2 + |1|^2 = 2.0 (classical sum, no interference)
    i_wave_center = compute_intensity(
        wavelength, slit_sep, slit_width, distance, 0.0, observer_active=False
    )
    i_obs_center = compute_intensity(
        wavelength, slit_sep, slit_width, distance, 0.0, observer_active=True
    )
    assert math.isclose(i_wave_center, 4.0)
    assert math.isclose(i_obs_center, 2.0)

    #first destructive fringe occurs where delta_r = wavelength / 2
    # y_min aprox (wavelength * distance) / (2 * slit_sep) = 0.0025 m
    y_dark = (wavelength * distance) / (2.0 * slit_sep)
    i_wave_dark = compute_intensity(
        wavelength, slit_sep, slit_width, distance, y_dark, observer_active=False
    )
    i_obs_dark = compute_intensity(
        wavelength, slit_sep, slit_width, distance, y_dark, observer_active=True
    )
    assert i_wave_dark < 1e-4
    assert i_obs_dark > 1.9


def test_screen_profile_and_normalization() -> None:
    profile = compute_screen_profile(
        wavelength=632.8e-9,
        slit_separation=2e-4,
        slit_width=2e-5,
        screen_distance=1.5,
        screen_half_width=0.02,
        num_points=5,
        observer_active=False,
    )
    assert len(profile) == 5
    assert math.isclose(profile[0][0], -0.02)
    assert math.isclose(profile[2][0], 0.0)
    assert math.isclose(profile[4][0], 0.02)

    probs = normalize_intensities([pt[1] for pt in profile])
    assert math.isclose(sum(probs), 1.0)

    with pytest.raises(ValueError):
        compute_screen_profile(500e-9, 1e-4, 1e-5, 1.0, 0.0, 10)
    with pytest.raises(ValueError):
        compute_screen_profile(500e-9, 1e-4, 1e-5, 1.0, 0.01, 1)
    with pytest.raises(ValueError):
        normalize_intensities([])
    with pytest.raises(ValueError):
        normalize_intensities([0.0, 0.0])
