"""Scalar quantities and pointwise lifting, without the Bilt compiler."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, assert_type, overload, reveal_type


@dataclass(frozen=True)
class Tensor:
    values: tuple[float, ...]
    axis: str


type Number = float | Tensor


class Quantity(Protocol):
    @property
    def value(self) -> Number: ...

    def convert_to(self, unit: "BroadUnit") -> "Quantity": ...


@dataclass(frozen=True)
class BroadUnit:
    seconds: float

    def __rmul__(self, value: float) -> Quantity:
        # The initial Bilt 0.5 overload widened a known scalar to Quantity.
        return _ScalarQuantity(float(value), self)


class Unit(BroadUnit):
    def __rmul__(self, value: float) -> "_ScalarQuantity":
        # The fix in Bilt: preserve the concrete scalar return type.
        return _ScalarQuantity(float(value), self)


@dataclass(frozen=True)
class _ScalarQuantity:
    value: float
    unit: BroadUnit

    def convert_to(self, unit: BroadUnit) -> "_ScalarQuantity":
        return _ScalarQuantity(self.value * self.unit.seconds / unit.seconds, unit)


@dataclass(frozen=True)
class QuantityTensor:
    value: Tensor
    unit: BroadUnit

    def convert_to(self, unit: BroadUnit) -> "QuantityTensor":
        scale = self.unit.seconds / unit.seconds
        return QuantityTensor(
            Tensor(tuple(v * scale for v in self.value.values), self.value.axis),
            unit,
        )


broad_year = BroadUnit(365.25 * 24 * 60 * 60)
year = Unit(broad_year.seconds)
second = Unit(1.0)


def calendar_year_broad(start_modeling_time: float) -> int:
    # Reduced from the CYOF migration regression (Bilt PR #556).
    seconds_per_year = (1.0 * broad_year).convert_to(second).value
    reveal_type(seconds_per_year)  # float | Tensor, despite known scalar input  # check: revealed type: Tensor | float
    return int(2020 + start_modeling_time / seconds_per_year)  # Static error  # check: false-positive unsupported-operation


def calendar_year(start_modeling_time: float) -> int:
    seconds_per_year = (1.0 * year).convert_to(second).value
    assert_type(seconds_per_year, float)
    return int(2020 + start_modeling_time / seconds_per_year)


def kinetic_energy(mass: float, velocity: float) -> float:
    return 0.5 * mass * velocity**2


class Pointwise:
    """Toy evaluation of a binary scalar relationship over one named axis."""

    def __init__(self, function: Callable[[float, float], float]) -> None:
        self.function = function

    @overload
    def __call__(self, a: float, b: float) -> float: ...
    @overload
    def __call__(self, a: Tensor, b: Number) -> Tensor: ...
    @overload
    def __call__(self, a: Number, b: Tensor) -> Tensor: ...
    @overload
    def __call__(self, a: Number, b: Number) -> Number: ...

    def __call__(self, a: Number, b: Number) -> Number:
        if isinstance(a, Tensor):
            if isinstance(b, Tensor):
                if a.axis != b.axis or len(a.values) != len(b.values):
                    raise ValueError("This toy only supports matching axes")
                return Tensor(
                    tuple(self.function(x, y) for x, y in zip(a.values, b.values)),
                    a.axis,
                )
            return Tensor(tuple(self.function(x, b) for x in a.values), a.axis)
        if isinstance(b, Tensor):
            return Tensor(tuple(self.function(a, y) for y in b.values), b.axis)
        return self.function(a, b)


energy = Pointwise(kinetic_energy)


def energy_broad(mass: Number, velocity: Number) -> Number:
    # A union accepts both representations but loses the result's shape.
    return energy(mass, velocity)


def typing_examples(t: Tensor, q: Quantity, qt: QuantityTensor) -> None:
    assert_type((1 * year).convert_to(second).value, float)
    assert_type(qt.convert_to(second).value, Tensor)
    assert_type(q.convert_to(second).value, Number)

    reveal_type(energy_broad(2.0, 3.0))  # Want: float  # check: revealed type: Tensor | float
    # Fixed-arity overloads can recover these cases.
    assert_type(energy(2.0, 3.0), float)
    assert_type(energy(2.0, t), Tensor)
    assert_type(energy(t, 3.0), Tensor)
    assert_type(energy(t, t), Tensor)


if __name__ == "__main__":
    assert calendar_year(year.seconds) == 2021
    t = Tensor((2.0, 3.0), "time")
    assert QuantityTensor(t, year).convert_to(second).value == Tensor(
        (2.0 * year.seconds, 3.0 * year.seconds), "time"
    )
    assert energy(2.0, 3.0) == 9.0
    assert energy(2.0, t) == Tensor((4.0, 9.0), "time")
    assert energy(t, 2.0) == Tensor((4.0, 6.0), "time")
    assert energy(t, t) == Tensor((4.0, 13.5), "time")
