"""Same axis, same size, different coordinate labels."""

from dataclasses import dataclass
from typing import Literal, assert_type
from unittest import TestCase

type Location = Literal["location"]
type Route = Literal["route"]


@dataclass(frozen=True)
class Tensor[Axis: str, Label: str]:
    axis: Axis
    entries: tuple[tuple[Label, float], ...]

    def __post_init__(self) -> None:
        if len(dict(self.entries)) != len(self.entries):
            raise ValueError("Duplicate coordinate")

    def __add__(self, other: "Tensor[Axis, Label]") -> "Tensor[Axis, Label]":
        right = dict(other.entries)
        if self.axis != other.axis or dict(self.entries).keys() != right.keys():
            raise ValueError("Incompatible coordinate domains")
        return Tensor(self.axis, tuple((k, v + right[k]) for k, v in self.entries))


type City = Literal["London", "Paris", "Berlin", "Rome"]
type Locations = Tensor[Location, City]


if __name__ == "__main__":
    a: Locations = Tensor("location", (("London", 1), ("Paris", 2)))
    b: Locations = Tensor("location", (("Paris", 3), ("London", 4)))
    c: Locations = Tensor("location", (("Berlin", 5), ("Rome", 6)))
    route: Tensor[Route, City] = Tensor("route", a.entries)

    result = assert_type(a + b, Locations)
    assert result.entries == (("London", 5), ("Paris", 5))
    assert (b + a).entries == (("Paris", 5), ("London", 5))
    with TestCase().assertRaises(ValueError):
        a + route  # check: unsupported-operation
    with TestCase().assertRaises(ValueError):
        # Same label vocabulary, different sets.
        a + c  # check: missed
    with TestCase().assertRaises(ValueError):
        Tensor("location", (("London", 1), ("London", 2)))  # check: missed
