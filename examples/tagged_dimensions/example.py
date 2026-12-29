"""A mass-only toy of Bilt's tagged dimension algebra."""

from dataclasses import dataclass
from unittest import TestCase
from typing import Annotated, Literal, assert_type, reveal_type

type Factors = tuple[tuple[str, int], ...]
type Mass = tuple[tuple[Literal[""], Literal[1]]]
type CO2Mass = tuple[tuple[Literal["CO2"], Literal[1]]]
type HydrogenMass = tuple[tuple[Literal["hydrogen"], Literal[1]]]


@dataclass(frozen=True)
class Metadata[Name: str]:
    value: Name


def combine(a: Factors, b: Factors, sign: int = 1) -> Factors:
    factors = dict(a)
    for tag, power in b:
        factors[tag] = factors.get(tag, 0) + sign * power
    return tuple(sorted((tag, power) for tag, power in factors.items() if power))


@dataclass(frozen=True)
class Unit[D: Factors]:
    factors: D

    def __rmul__(self, value: float) -> "Quantity[D]":
        return Quantity(float(value), self)

    def __mul__[E: Factors](
        self, other: "Unit[E] | Metadata[str]"
    ) -> "Unit[Factors]":
        if isinstance(other, Metadata):
            # This toy only attaches tags to an ordinary mass.
            if self.factors != (("", 1),):
                raise ValueError("Expected untagged mass")
            return Unit(((other.value, 1),))
        return Unit(combine(self.factors, other.factors))

    def __truediv__[E: Factors](self, other: "Unit[E]") -> "Unit[Factors]":
        return Unit(combine(self.factors, other.factors, -1))

    def strip_metadata(self) -> "Unit[Factors]":
        power = sum(power for _, power in self.factors)
        return Unit((("", power),) if power else ())


@dataclass(frozen=True)
class Quantity[D: Factors]:
    value: float
    unit: Unit[D]

    def convert_to(self, unit: Unit[D]) -> "Quantity[D]":
        if self.unit.factors != unit.factors:
            raise ValueError("Incompatible tagged dimensions")
        return Quantity(self.value, unit)

    def __add__(self, other: "Quantity[D]") -> "Quantity[D]":
        return Quantity(self.value + other.convert_to(self.unit).value, self.unit)

    def __mul__[E: Factors](
        self, other: "Quantity[E] | Metadata[str]"
    ) -> "Quantity[Factors]":
        if isinstance(other, Metadata):
            return Quantity(self.value, self.unit * other)
        return Quantity(self.value * other.value, self.unit * other.unit)

    def strip_metadata(self) -> "Quantity[Factors]":
        return Quantity(self.value, self.unit.strip_metadata())


kilogram: Unit[Mass] = Unit((("", 1),))
co2: Metadata[Literal["CO2"]] = Metadata("CO2")
hydrogen: Metadata[Literal["hydrogen"]] = Metadata("hydrogen")


def tagged_mass[Name: str](
    tag: Metadata[Name],
) -> Unit[tuple[tuple[Name, Literal[1]]]]:
    # A specialised constructor can preserve a literal tag with today's typing.
    return Unit(((tag.value, 1),))


co2_kg = tagged_mass(co2)
hydrogen_kg = tagged_mass(hydrogen)

# Bilt puts the tag into the physical dimension in Annotated.
type AnnotatedCO2 = Annotated[Quantity[Factors], co2_kg.factors]
type AnnotatedHydrogen = Annotated[Quantity[Factors], hydrogen_kg.factors]


def annotated_example(a: AnnotatedCO2, b: AnnotatedHydrogen) -> None:
    a + b  # Want: error; ordinary Annotated metadata is ignored.  # check: missed


def typing_examples(a: Quantity[CO2Mass], b: Quantity[HydrogenMass]) -> None:
    assert_type(2.0 * co2_kg, Quantity[CO2Mass])
    a + b  # Expected error: different tagged dimensions.  # check: unsupported-operation
    a.convert_to(hydrogen_kg)  # Expected error: different tagged dimensions.  # check: bad-argument-type
    reveal_type(2.0 * kilogram * co2)  # Want: Quantity[CO2Mass]  # check: revealed type: Quantity[tuple[tuple[str, int], ...]]

    factor = 10.0 * (co2_kg / hydrogen_kg)
    # Want: a signed map of tagged factors, CO2: +1 and hydrogen: -1.
    reveal_type(factor)  # check: revealed type: Quantity[tuple[tuple[str, int], ...]]
    reveal_type(b * factor)  # Want: Quantity[CO2Mass]  # check: revealed type: Quantity[tuple[tuple[str, int], ...]]
    reveal_type(a.strip_metadata())  # Want: Quantity[Mass]  # check: revealed type: Quantity[tuple[tuple[str, int], ...]]


if __name__ == "__main__":
    fuel = 2.0 * hydrogen_kg
    emissions = 20.0 * co2_kg
    assert 2.0 * kilogram * hydrogen == fuel
    factor = 10.0 * (co2_kg / hydrogen_kg)
    assert factor.unit.factors == (("CO2", 1), ("hydrogen", -1))
    assert factor.unit.strip_metadata().factors == ()
    assert fuel * factor == emissions
    assert (hydrogen_kg / hydrogen_kg).factors == ()
    assert emissions.strip_metadata() == 20.0 * kilogram
    assert emissions + emissions == 40.0 * co2_kg

    for invalid in (
        lambda: emissions + fuel,  # check: unsupported-operation
        lambda: emissions.convert_to(hydrogen_kg),  # check: bad-argument-type
        lambda: emissions.convert_to(kilogram),  # check: bad-argument-type
    ):
        with TestCase().assertRaises(ValueError):
            invalid()
