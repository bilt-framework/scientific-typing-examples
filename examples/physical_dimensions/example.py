"""A scalar-only version of Bilt's unit and dimension API."""

from dataclasses import dataclass
from math import isclose
from unittest import TestCase
from typing import Annotated, Literal, assert_type, reveal_type

type Dimension = tuple[int, int, int]  # mass, length, time

type Length = tuple[Literal[0], Literal[1], Literal[0]]
type Time = tuple[Literal[0], Literal[0], Literal[1]]
type Speed = tuple[Literal[0], Literal[1], Literal[-1]]


@dataclass(frozen=True)
class Unit[D: Dimension]:
    dimension: D
    scale: float = 1.0

    def __rmul__(self, value: float) -> 'Quantity[D]':
        return Quantity(value, self)

    def __truediv__[E: Dimension](self, other: 'Unit[E]') -> 'Unit[Dimension]':
        m, l, t = self.dimension
        n, k, s = other.dimension
        return Unit((m - n, l - k, t - s), self.scale / other.scale)

    def __pow__(self, exponent: int) -> 'Unit[Dimension]':
        m, l, t = self.dimension
        return Unit((m * exponent, l * exponent, t * exponent), self.scale**exponent)


@dataclass(frozen=True)
class Quantity[D: Dimension]:
    value: float
    unit: Unit[D]

    def convert_to(self, unit: Unit[D]) -> 'Quantity[D]':
        if self.unit.dimension != unit.dimension:
            raise ValueError('Incompatible dimensions')
        return Quantity(self.value * self.unit.scale / unit.scale, unit)

    def __add__(self, other: 'Quantity[D]') -> 'Quantity[D]':
        return Quantity(self.value + other.convert_to(self.unit).value, self.unit)

    def __truediv__[E: Dimension](self, other: 'Quantity[E]') -> 'Quantity[Dimension]':
        return Quantity(self.value / other.value, self.unit / other.unit)

    def __pow__(self, exponent: int) -> 'Quantity[Dimension]':
        return Quantity(self.value**exponent, self.unit**exponent)


meter: Unit[Length] = Unit((0, 1, 0))
kilometer: Unit[Length] = Unit((0, 1, 0), 1000.0)
second: Unit[Time] = Unit((0, 0, 1))

# Like Bilt, a dimension annotation should not prescribe a particular unit.
LENGTH = meter.dimension
TIME = second.dimension
type AnnotatedLength = Annotated[Quantity[Dimension], LENGTH]
type AnnotatedTime = Annotated[Quantity[Dimension], TIME]


def annotated_example(distance: AnnotatedLength, duration: AnnotatedTime) -> None:
    distance + duration  # Want: error. Annotated metadata is ignored by normal typing.  # check: missed


def typing_examples(distance: Quantity[Length], duration: Quantity[Time]) -> None:
    assert_type(distance.convert_to(meter), Quantity[Length])
    distance + duration  # Expected error: incompatible generic dimensions.  # check: unsupported-operation
    distance.convert_to(second)  # Expected error: incompatible generic dimensions.  # check: bad-argument-type
    reveal_type(distance / duration)  # Want: Quantity[Speed]  # check: revealed type: Quantity[tuple[int, int, int]]
    reveal_type(distance**2)  # Want: Quantity[tuple[Literal[0], Literal[2], Literal[0]]]  # check: revealed type: Quantity[tuple[int, int, int]]


if __name__ == '__main__':
    distance = 5.0 * kilometer
    assert distance.convert_to(meter).value == 5000.0
    assert (distance + 500.0 * meter).value == 5.5
    speed = distance / (100.0 * second)
    assert speed.unit.dimension == (0, 1, -1)
    assert isclose(speed.convert_to(meter / second).value, 50.0)
    assert (distance**2).unit.dimension == (0, 2, 0)
    for invalid in (
        lambda: distance + 1.0 * second,  # check: unsupported-operation
        lambda: distance.convert_to(second),  # check: bad-argument-type
    ):
        with TestCase().assertRaises(ValueError):
            invalid()
