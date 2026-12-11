"""Unit and integration tests for DoubleSlitService."""

import math
import pytest
from src.services.simulation_service import DoubleSlitService, SimulationResult
from src.validators.simulation_validator import ValidationError


def test_presets_access_and_validation() -> None:
    service = DoubleSlitService()
    all_presets = service.get_presets()
    assert len(all_presets) == 4

    for name in all_presets:
        preset = service.get_preset(name)
        result = service.run_simulation(
            **preset, num_points=201, num_particles=200, seed=42
        )
        assert isinstance(result, SimulationResult)
        assert len(result.screen_y) == 201
        assert len(result.particle_hits) == 200
        assert result.fringe_spacing > 0

    with pytest.raises(KeyError):
        service.get_preset("Nonexistent Laser")


def test_sample_particles_determinism_and_errors() -> None:
    ys = [-1.0, 0.0, 1.0]
    probs = [0.2, 0.6, 0.2]

    hits_a = DoubleSlitService.sample_particles(ys, probs, count=50, seed=123)
    hits_b = DoubleSlitService.sample_particles(ys, probs, count=50, seed=123)
    assert hits_a == hits_b
    assert all(h in ys for h in hits_a)

    with pytest.raises(ValueError):
        DoubleSlitService.sample_particles([], [], count=10)
    with pytest.raises(ValueError):
        DoubleSlitService.sample_particles([0.0, 1.0], [1.0], count=10)
    with pytest.raises(ValueError):
        DoubleSlitService.sample_particles(ys, probs, count=0)


def test_integration_wave_vs_observer_comparison() -> None:
    service = DoubleSlitService()
    preset = service.get_preset("Red He-Ne Laser (632.8 nm)")

    wave_res, obs_res = service.compare_wave_and_observer(
        **preset, num_points=301, num_particles=500, seed=7
    )

    # Center point (index 150) has intensity ~4.0 in wave mode vs ~2.0 with observer
    center_idx = 150
    assert math.isclose(wave_res.intensities[center_idx], 4.0, rel_tol=1e-6)
    assert math.isclose(obs_res.intensities[center_idx], 2.0, rel_tol=1e-6)
    assert math.isclose(wave_res.max_intensity, 4.0, rel_tol=1e-6)
    assert math.isclose(obs_res.max_intensity, 2.0, rel_tol=1e-6)

    # Wave mode must exhibit destructive interference troughs close to 0
    assert min(wave_res.intensities) < 1e-3

    # End-to-end validation must still reject invalid raw inputs
    with pytest.raises(ValidationError):
        service.run_simulation(
            wavelength=-500e-9,
            slit_separation=2e-4,
            slit_width=2e-5,
            screen_distance=1.5,
            screen_half_width=0.02,
        )
