"""Unit tests for the SimulationValidator input validation layer."""

import pytest
from src.validators.simulation_validator import (
    SimulationParameters,
    SimulationValidator,
    ValidationError,
)


def _valid_kwargs() -> dict:
    return {
        "wavelength": 500e-9,
        "slit_separation": 2e-4,
        "slit_width": 2e-5,
        "screen_distance": 1.0,
        "screen_half_width": 0.02,
        "num_points": 400,
        "num_particles": 500,
        "observer_active": False,
    }


def test_valid_parameters_numeric_and_string_inputs() -> None:
    params = SimulationValidator.validate_parameters(**_valid_kwargs())
    assert isinstance(params, SimulationParameters)
    assert params.wavelength == 500e-9
    assert params.num_points == 400
    assert params.observer_active is False

    params_str = SimulationValidator.validate_parameters(
        wavelength="632.8e-9",
        slit_separation="0.0002",
        slit_width="0.00002",
        screen_distance="1.5",
        screen_half_width="0.03",
        num_points="300",
        num_particles=250.0,
        observer_active=True,
    )
    assert params_str.num_points == 300
    assert params_str.num_particles == 250
    assert params_str.observer_active is True


@pytest.mark.parametrize(
    "bad_float",
    [True, False, "abc", None, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_float_types_and_non_finite(bad_float: object) -> None:
    kwargs = _valid_kwargs()
    kwargs["wavelength"] = bad_float
    with pytest.raises(ValidationError):
        SimulationValidator.validate_parameters(**kwargs)


@pytest.mark.parametrize(
    "bad_int",
    [True, False, 100.5, float("inf"), "abc", None, [100]],
)
def test_invalid_integer_types(bad_int: object) -> None:
    kwargs = _valid_kwargs()
    kwargs["num_points"] = bad_int
    with pytest.raises(ValidationError):
        SimulationValidator.validate_parameters(**kwargs)


def test_physical_range_and_constraint_violations() -> None:
    for bad_wl in (1e-15, 0.1):
        kw = _valid_kwargs()
        kw["wavelength"] = bad_wl
        with pytest.raises(ValidationError):
            SimulationValidator.validate_parameters(**kw)

    for bad_sep in (1e-12, 5.0):
        kw = _valid_kwargs()
        kw["slit_separation"] = bad_sep
        with pytest.raises(ValidationError):
            SimulationValidator.validate_parameters(**kw)

    for bad_width in (0.0, -1e-5, 2e-4, 3e-4):
        kw = _valid_kwargs()
        kw["slit_width"] = bad_width
        with pytest.raises(ValidationError):
            SimulationValidator.validate_parameters(**kw)

    for bad_dist in (1e-4, 200.0):
        kw = _valid_kwargs()
        kw["screen_distance"] = bad_dist
        with pytest.raises(ValidationError):
            SimulationValidator.validate_parameters(**kw)

    for bad_hw in (1e-6, 50.0):
        kw = _valid_kwargs()
        kw["screen_half_width"] = bad_hw
        with pytest.raises(ValidationError):
            SimulationValidator.validate_parameters(**kw)

    for bad_pts in (10, 10000):
        kw = _valid_kwargs()
        kw["num_points"] = bad_pts
        with pytest.raises(ValidationError):
            SimulationValidator.validate_parameters(**kw)

    for bad_part in (0, 500000):
        kw = _valid_kwargs()
        kw["num_particles"] = bad_part
        with pytest.raises(ValidationError):
            SimulationValidator.validate_parameters(**kw)

    kw = _valid_kwargs()
    kw["observer_active"] = "yes"
    with pytest.raises(ValidationError):
        SimulationValidator.validate_parameters(**kw)
