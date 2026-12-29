"""One logical domain, two layouts. Model metadata only, without array storage."""

from dataclasses import dataclass
from typing import Literal, assert_type, reveal_type
from unittest import TestCase

type Time = Literal["time"]
type Location = Literal["location"]
type Twelve = Literal[12]
type Fifty = Literal[50]


@dataclass(frozen=True)
class Axis[Name: str, Size: int]:
    name: Name
    size: Size
    stride: int  # In elements, not bytes.


@dataclass(frozen=True)
class Array[M: int, N: int]:
    shape: tuple[M, N]
    strides: tuple[int, int]


@dataclass(frozen=True)
class Matrix[A: str, M: int, B: str, N: int]:
    first: Axis[A, M]
    second: Axis[B, N]

    def __post_init__(self) -> None:
        if self.first.name == self.second.name:
            raise ValueError("Duplicate axis")

    @property
    def domain(self) -> dict[str, int]:
        return {self.first.name: self.first.size, self.second.name: self.second.size}

    def transpose(self) -> "Matrix[B, N, A, M]":
        return Matrix(self.second, self.first)

    @property
    def values(self) -> Array[M, N]:
        return Array(
            (self.first.size, self.second.size),
            (self.first.stride, self.second.stride),
        )

    def mean_shape(self, over: str) -> tuple[int]:
        if over == self.first.name:
            return (self.second.size,)
        if over == self.second.name:
            return (self.first.size,)
        raise ValueError("Missing axis")

    def broadcast_shape(self, other: Axis[str, int]) -> tuple[int, ...]:
        # Keep the left layout order, append only a new name.
        sizes = self.domain
        if other.name in sizes and sizes[other.name] != other.size:
            raise ValueError("Conflicting extents")
        sizes[other.name] = other.size
        return tuple(sizes.values())


def needs_time_location(x: Matrix[Time, int, Location, int]) -> None:
    # The ordered signature is deliberately too strict for this logical test.
    if x.domain.keys() != {"time", "location"}:
        raise ValueError("Wrong domain")


def needs_12_by_50(x: Array[Twelve, Fifty]) -> None:
    if x.shape != (12, 50):
        raise ValueError("Wrong positional shape")


def typing_examples[T: int](
    a: Matrix[Time, Twelve, Location, Fifty],
    symbolic: Matrix[Time, T, Location, Fifty],
    unknown: Axis[Location, int],
) -> None:
    assert_type(symbolic.transpose().values, Array[Fifty, T])
    assert_type(a.values, Array[Twelve, Fifty])
    assert_type(a.transpose().values, Array[Fifty, Twelve])
    reveal_type(a.mean_shape("time"))  # check: revealed type: tuple[int]
    reveal_type(a.broadcast_shape(unknown))  # check: revealed type: tuple[int, ...]
    reveal_type(a.broadcast_shape(Axis("scenario", 4, 1)))  # check: revealed type: tuple[int, ...]


if __name__ == "__main__":
    time: Axis[Time, Twelve] = Axis("time", 12, 50)
    location: Axis[Location, Fifty] = Axis("location", 50, 1)
    a = Matrix(time, location)
    b = a.transpose()
    assert a.domain == b.domain == {"time": 12, "location": 50}
    assert a.values == Array((12, 50), (50, 1))
    assert b.values == Array((50, 12), (1, 50))
    assert b.transpose() == a
    needs_time_location(a)
    needs_time_location(b)  # check: false-positive bad-argument-type
    needs_12_by_50(a.values)
    assert a.mean_shape("time") == b.mean_shape("time") == (50,)
    assert a.broadcast_shape(location) == (12, 50)
    assert b.broadcast_shape(location) == (50, 12)
    assert a.broadcast_shape(Axis("scenario", 4, 1)) == (12, 50, 4)

    # Equal extents hide a permutation in the shape, but not in the strides.
    square = Matrix(Axis("time", 12, 12), Axis("location", 12, 1))
    assert square.values.shape == square.transpose().values.shape
    assert square.values.strides != square.transpose().values.strides

    with TestCase().assertRaises(ValueError):
        needs_12_by_50(b.values)  # check: bad-argument-type
    with TestCase().assertRaises(ValueError):
        a.mean_shape("scenario")  # check: missed
    with TestCase().assertRaises(ValueError):
        a.broadcast_shape(Axis("location", 51, 1))  # check: missed
    with TestCase().assertRaises(ValueError):
        Matrix(time, time)  # check: missed
