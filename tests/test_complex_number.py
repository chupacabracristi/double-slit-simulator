"""Unit tests for the custom ComplexNumber class."""

import math
import pytest
from src.maths_framework.complex_number import ComplexNumber


def test_initialization_and_equality() -> None:
    z_default = ComplexNumber()
    assert z_default == ComplexNumber(0.0, 0.0)

    z1 = ComplexNumber(3, -4)
    z2 = ComplexNumber(3.0, -4.0)
    assert z1 == z2
    assert z1 != ComplexNumber(3.0, 4.0)
    assert (z1 == "not_a_complex_number") is False


def test_from_polar_and_properties() -> None:
    z = ComplexNumber.from_polar(2.0, math.pi / 2)
    assert z == ComplexNumber(0.0, 2.0)
    assert math.isclose(z.magnitude(), 2.0)
    assert math.isclose(z.magnitude_squared(), 4.0)
    assert math.isclose(z.phase(), math.pi / 2)

    with pytest.raises(ValueError):
        ComplexNumber.from_polar(-1.0, 0.0)


def test_conjugate_and_repr() -> None:
    z_pos = ComplexNumber(2.0, 3.0)
    z_neg = z_pos.conjugate()
    assert z_neg == ComplexNumber(2.0, -3.0)
    assert repr(z_pos) == "ComplexNumber(2.0 + 3.0i)"
    assert repr(z_neg) == "ComplexNumber(2.0 - 3.0i)"


def test_addition_and_subtraction() -> None:
    z1 = ComplexNumber(4.0, 3.0)
    z2 = ComplexNumber(1.0, -2.0)

    assert z1 + z2 == ComplexNumber(5.0, 1.0)
    assert z1 + 2.5 == ComplexNumber(6.5, 3.0)
    assert z1 - z2 == ComplexNumber(3.0, 5.0)
    assert z1 - 1 == ComplexNumber(3.0, 3.0)

    with pytest.raises(TypeError):
        _ = z1 + "invalid"
    with pytest.raises(TypeError):
        _ = z1 - "invalid"


def test_multiplication() -> None:
    z1 = ComplexNumber(2.0, 3.0)
    z2 = ComplexNumber(4.0, -5.0)

    # (2 + 3i)(4 - 5i) = 8 - 10i + 12i - 15i^2 = 23 + 2i
    assert z1 * z2 == ComplexNumber(23.0, 2.0)
    assert z1 * 3 == ComplexNumber(6.0, 9.0)
    assert 3 * z1 == ComplexNumber(6.0, 9.0)

    with pytest.raises(TypeError):
        _ = z1 * "invalid"
    with pytest.raises(TypeError):
        _ = "invalid" * z1


def test_division_and_zero_division() -> None:
    z1 = ComplexNumber(23.0, 2.0)
    z2 = ComplexNumber(4.0, -5.0)

    assert z1 / z2 == ComplexNumber(2.0, 3.0)
    assert ComplexNumber(6.0, -8.0) / 2 == ComplexNumber(3.0, -4.0)

    with pytest.raises(ZeroDivisionError):
        _ = z1 / 0
    with pytest.raises(ZeroDivisionError):
        _ = z1 / ComplexNumber(0.0, 0.0)
    with pytest.raises(TypeError):
        _ = z1 / "invalid"
