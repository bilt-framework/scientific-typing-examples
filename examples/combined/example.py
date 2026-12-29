"""Track dimensions and logical domains together, without numerical arrays."""

from dataclasses import dataclass
from typing import Literal, reveal_type
from unittest import TestCase

# Fixed factors for this example only: length, fuel mass, CO2 mass.
# The last two are distinct tagged mass factors, not separate SI base units.
type Dimension = tuple[int, int, int]
type Distance = tuple[Literal[1], Literal[0], Literal[0]]
type FuelIntensity = tuple[Literal[-1], Literal[1], Literal[0]]
type FuelMass = tuple[Literal[0], Literal[1], Literal[0]]
type EmissionFactor = tuple[Literal[0], Literal[-1], Literal[1]]
type CO2Mass = tuple[Literal[0], Literal[0], Literal[1]]
type Route = Literal["route"]
type Scenario = Literal["scenario"]


@dataclass(frozen=True)
class Quantity[D: Dimension, *Axes]:
    dimension: D
    axes: tuple[*Axes]

    def __mul__[E: Dimension, *Other](
        self, other: "Quantity[E, *Other]"
    ) -> "Quantity[Dimension, *tuple[object, ...]]":
        l, fuel, co2 = self.dimension
        dl, dfuel, dco2 = other.dimension
        return Quantity(
            (l + dl, fuel + dfuel, co2 + dco2),
            tuple(dict.fromkeys((*self.axes, *other.axes))),
        )

    def sum(self, over: object) -> "Quantity[D, *tuple[object, ...]]":
        if over not in self.axes:
            raise ValueError("Missing reduction axis")
        return Quantity(
            self.dimension,
            tuple(a for a in self.axes if a != over),
        )


def needs_co2_by_scenario(q: Quantity[CO2Mass, Scenario]) -> None:
    pass


def typing_examples(
    distance: Quantity[Distance, Route],
    intensity: Quantity[FuelIntensity, Scenario],
    factor: Quantity[EmissionFactor],
    fuel: Quantity[FuelMass, Route, Scenario],
    emissions: Quantity[CO2Mass, Route, Scenario],
    total: Quantity[CO2Mass, Scenario],
    fuel_total: Quantity[FuelMass, Scenario],
) -> None:
    # A single expression must propagate both independent kinds of metadata.
    reveal_type(distance * intensity)  # Want: Quantity[FuelMass, Route, Scenario]  # check: revealed type: Quantity[tuple[int, int, int], *tuple[object, ...]]
    reveal_type(fuel * factor)  # Want: Quantity[CO2Mass, Route, Scenario]  # check: revealed type: Quantity[tuple[int, int, int], *tuple[object, ...]]
    reveal_type(emissions.sum("route"))  # Want: Quantity[CO2Mass, Scenario]  # check: revealed type: Quantity[tuple[Literal[0], Literal[0], Literal[1]], *tuple[object, ...]]
    needs_co2_by_scenario(total)  # OK
    needs_co2_by_scenario(emissions)  # Expected error: extra axis  # check: bad-argument-type
    needs_co2_by_scenario(fuel_total)  # Expected error: wrong dimension  # check: bad-argument-type
    needs_co2_by_scenario((distance * intensity * factor).sum("route"))  # Want: OK  # check: false-positive bad-argument-type
    emissions.sum("time")  # Want: static error, missing axis  # check: missed


if __name__ == "__main__":
    distance: Quantity[Distance, Route] = Quantity((1, 0, 0), ("route",))
    intensity: Quantity[FuelIntensity, Scenario] = Quantity((-1, 1, 0), ("scenario",))
    # No axes: a scalar emissions factor shared by every route and scenario.
    factor: Quantity[EmissionFactor] = Quantity((0, -1, 1), ())

    fuel = distance * intensity
    assert fuel.dimension == (0, 1, 0)
    assert fuel.axes == ("route", "scenario")
    emissions = fuel * factor
    assert emissions.dimension == (0, 0, 1)
    assert emissions.axes == ("route", "scenario")
    total = emissions.sum("route")
    assert total.dimension == (0, 0, 1)
    assert total.axes == ("scenario",)

    with TestCase().assertRaises(ValueError):
        emissions.sum("time")
