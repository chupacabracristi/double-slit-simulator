"""Custom complex number implementation for wave interference calculations."""

import math
from typing import Union


Number = Union[int, float]


class ComplexNumber:
    #represents a complex number z = real + imag * i built from scratch

    def __init__(self, real: float = 0.0, imag: float = 0.0) -> None:
        """initialize a complex number with real and imaginary parts

        args:
            real: the real component of the complex nr
            imag: the imaginary component of the complex nr
        """
        self.real = float(real)
        self.imag = float(imag)

    @classmethod
    def from_polar(cls, magnitude: float, phase: float) -> "ComplexNumber":
        """construct a complex number from polar coordinates r * e^(i * phase)

        args:
            magnitude: the modulus (amplitude) r >= 0
            phase: the phase angle in radians

        returns:
            a complexnr equal to magnitude * (cos(phase) + i * sin(phase))

        raises:
            valueError: if magnitude is negative
        """
        if magnitude < 0:
            raise ValueError("Magnitude must be non-negative.")
        return cls(
            real=magnitude * math.cos(phase),
            imag=magnitude * math.sin(phase),
        )

    def magnitude(self) -> float:
        #return the modulus |z| = sqrt(real^2 + imag^2)
        return math.hypot(self.real, self.imag)

    def magnitude_squared(self) -> float:
        #return |z|^2 = real^2 + imag^2 (proportional to wave intensity)
        return self.real * self.real + self.imag * self.imag

    def phase(self) -> float:
        #return the principal argument (phase angle) in radians in [-pi, pi]
        return math.atan2(self.imag, self.real)

    def conjugate(self) -> "ComplexNumber":
        #return the complex conjugate (real - imag * i)
        return ComplexNumber(self.real, -self.imag)

    def __add__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        #add another ComplexNumber or real scalar
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real + other.real, self.imag + other.imag)
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real + other, self.imag)
        return NotImplemented

    def __sub__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        #subtract another complexnumber or real scalar
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real - other.real, self.imag - other.imag)
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real - other, self.imag)
        return NotImplemented

    def __mul__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        #multiply by another ccomplexnumber or real scalar
        if isinstance(other, ComplexNumber):
            real_part = self.real * other.real - self.imag * other.imag
            imag_part = self.real * other.imag + self.imag * other.real
            return ComplexNumber(real_part, imag_part)
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real * other, self.imag * other)
        return NotImplemented

    def __rmul__(self, other: Number) -> "ComplexNumber":
        #support left multiplication by a real scalar (scalar * z)
        if isinstance(other, (int, float)):
            return ComplexNumber(self.real * other, self.imag * other)
        return NotImplemented

    def __truediv__(self, other: Union["ComplexNumber", Number]) -> "ComplexNumber":
        """divide by a non-zero ComplexNumber or real scalar

        raises:
            zeroDivisionError: if the divisor is zero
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
        #compare two complex nrs within floating-point tolerance
        if not isinstance(other, ComplexNumber):
            return False
        return math.isclose(self.real, other.real, rel_tol=1e-9, abs_tol=1e-12) and (
            math.isclose(self.imag, other.imag, rel_tol=1e-9, abs_tol=1e-12)
        )

    def __repr__(self) -> str:
        #return an unambiguous string representation of the complex nr
        sign = "+" if self.imag >= 0 else "-"
        return f"ComplexNumber({self.real} {sign} {abs(self.imag)}i)"
