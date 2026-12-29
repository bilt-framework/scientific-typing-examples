"""Temperatures and temperature differences on a shared Celsius scale."""

from dataclasses import dataclass
from typing import assert_type, overload
from unittest import TestCase


@dataclass(frozen=True)
class Difference:
    degrees: float

    def __add__(self, other: "Difference") -> "Difference":
        if not isinstance(other, Difference):
            return NotImplemented
        return Difference(self.degrees + other.degrees)

    def __sub__(self, other: "Difference") -> "Difference":
        if not isinstance(other, Difference):
            return NotImplemented
        return Difference(self.degrees - other.degrees)


@dataclass(frozen=True)
class Reading:
    degrees: float

    def __add__(self, other: Difference) -> "Reading":
        if not isinstance(other, Difference):
            return NotImplemented
        return Reading(self.degrees + other.degrees)

    __radd__ = __add__

    @overload
    def __sub__(self, other: "Reading") -> Difference: ...
    @overload
    def __sub__(self, other: Difference) -> "Reading": ...

    def __sub__(self, other: "Reading | Difference") -> "Difference | Reading":
        if isinstance(other, Reading):
            return Difference(self.degrees - other.degrees)
        return Reading(self.degrees - other.degrees)


if __name__ == "__main__":
    inlet = Reading(20)
    rise = Difference(10)
    outlet = Reading(30)
    assert assert_type(inlet + rise, Reading) == outlet
    assert assert_type(rise + inlet, Reading) == outlet
    assert assert_type(outlet - inlet, Difference) == rise
    assert assert_type(outlet - rise, Reading) == inlet
    assert assert_type(rise + rise, Difference) == Difference(20)
    assert rise - rise == Difference(0)

    with TestCase().assertRaises(TypeError):
        inlet + outlet  # check: unsupported-operation
    with TestCase().assertRaises(TypeError):
        rise - inlet  # check: unsupported-operation
