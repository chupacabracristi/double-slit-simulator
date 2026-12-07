"""Custom complex number implementation for wave interference calculations."""

import math
from typing import Union


Number = Union[int, float]


class ComplexNumber:
    """Represents a complex number z = real + imag * i built from scratch."""

    def __init__(self, real: float = 0.0, imag: float = 0.0) -> None:
        """Initialize a complex number with real and imaginary parts.

        Args:
            real: The real component of the complex number.
            imag: The imaginary component of the complex number.
        """
        self.real = float(real)
        self.imag = float(imag)

    @classmethod
    def from_polar(cls, magnitude: float, phase: float) -> "ComplexNumber":
        """Construct a complex number from polar coordinates r * e^(i * phase).

        Args:
            magnitude: The modulus (amplitude) r >= 0.
            phase: The phase angle in radians.

        Returns:
            A ComplexNumber equal to magnitude * (cos(phase) + i * sin(phase)).

        Raises:
            ValueError: If magnitude is negative.
        """
        if magnitude < 0:
            raise ValueError("Magnitude must be non-negative.")
        return cls(
            real=magnitude * math.cos(phase),
            imag=magnitude * math.sin(phase),
        )

    def magnitude(self) -> float:
        """Return the modulus |z| = sqrt(real^2 + imag^2)."""
        return math.hypot(self.real, self.imag)

    def magnitude_squared(self) -> float:
        """Return |z|^2 = real^2 + imag^2 (proportional to wave intensity)."""
        return self.real * self.real + self.imag * self.imag

    def phase(self) -> float:
        """Return the principal argument (phase angle) in radians in [-pi, pi]."""
        return math.atan2(self.imag, self.real)

    def conjugate(self) -> "ComplexNumber":
        """Return the complex conjugate (real - imag * i)."""
        return ComplexNumber(self.real, -self.imag)

    def __add__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Add another ComplexNumber or real scalar."""
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real + other.real, self.imag + other.imag)
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real + other, self.imag)
        return NotImplemented

    def __sub__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Subtract another ComplexNumber or real scalar."""
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real - other.real, self.imag - other.imag)
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real - other, self.imag)
        return NotImplemented

    def __mul__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Multiply by another ComplexNumber or real scalar."""
        if isinstance(other, ComplexNumber):
            real_part = self.real * other.real - self.imag * other.imag
            imag_part = self.real * other.imag + self.imag * other.real
            return ComplexNumber(real_part, imag_part)
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real * other, self.imag * other)
        return NotImplemented

    def __rmul__(self, other: Number) -> "ComplexNumber":
        """Support left multiplication by a real scalar (scalar * z)."""
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real * other, self.imag * other)
        return NotImplemented

    def __truediv__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """Divide by a non-zero ComplexNumber or real scalar.

        Raises:
            ZeroDivisionError: If the divisor is zero.
        """
        if isinstance(other, (int, float)):
            if other == 0:
                raise ZeroDivisionError("Cannot divide a complex number by zero.")
            return ComplexNumber(self.real / other, self.imag / other)
        if isinstance(other, ComplexNumber):
            denom = other.magnitude_squared()
            if denom == 0:
                raise ZeroDivisionError("Cannot divide by zero complex number.")
            real_part = (self.real * other.real + self.imag * other.imag) / denom
            imag_part = (self.imag * other.real - self.real * other.imag) / denom
            return ComplexNumber(real_part, imag_part)
        return NotImplemented

    def __eq__(self, other: object) -> bool:
        """Compare two complex numbers within floating-point tolerance."""
        if not isinstance(other, ComplexNumber):
            return False
        return math.isclose(self.real, other.real, rel_tol=1e-9, abs_tol=1e-12) and (
            math.isclose(self.imag, other.imag, rel_tol=1e-9, abs_tol=1e-12)
        )

    def __repr__(self) -> str:
        """Return an unambiguous string representation of the complex number."""
        sign = "+" if self.imag >= 0 else "-"
        return f"ComplexNumber({self.real} {sign} {abs(self.imag)}i)"
