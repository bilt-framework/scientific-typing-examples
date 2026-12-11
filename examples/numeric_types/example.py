"""Python's numeric annotations vs actual numeric representations."""

from dataclasses import dataclass
from typing import Literal, assert_type, overload, reveal_type


def identity(value: float) -> float:
    return value


def float_hex(value: float) -> str:
    # Valid for a float, but not for an int passed to this function.
    return value.hex()


def select(values: tuple[float, ...], index: int) -> float:
    # A discrete index, unlike a continuous coordinate.
    if type(index) is not int:
        raise TypeError("Expected an integer index")
    return values[index]


@dataclass(frozen=True)
class Quantity:
    value: float


class Unit:
    def __rmul__(self, value: float) -> Quantity:
        # Like Bilt's scalar quantity construction, normalise explicitly.
        return Quantity(float(value))

    def __pow__(self, exponent: int) -> "Unit":
        # Bilt's dimensioned unit powers require integer exponents.
        if type(exponent) is not int:
            raise TypeError("Expected an integer exponent")
        return self


meter = Unit()


@overload
def representation(value: int) -> Literal["integer"]: ...
@overload
def representation(value: float) -> Literal["floating"]: ...


def representation(value: int | float) -> Literal["integer", "floating"]:
    # The overloads overlap: a float annotation also accepts int.
    return "integer" if isinstance(value, int) else "floating"


def typing_examples(value: float, index: int) -> None:
    reveal_type(identity(1))  # float, even though the runtime value is an int
    float_hex(1)  # Accepted statically; fails at runtime.

    select((1.0, 2.0), index)  # OK
    select((1.0, 2.0), 1.0)  # Expected static error: float index
    select((1.0, 2.0), True)  # Want: error for an exact integer index

    assert_type((2 * meter).value, float)
    assert_type((2.0 * meter).value, float)
    meter**2  # OK
    meter**2.0  # Expected static error: float exponent
    meter**True  # Want: error for an exact integer exponent

    reveal_type(representation(value))
    # A variable annotated float can contain an int, so the second
    # overload cannot guarantee the actual runtime representation.


if __name__ == "__main__":
    assert type(identity(1)) is int
    assert type(identity(1.0)) is float
    assert select((1.0, 2.0), 1) == 2.0
    assert type((2 * meter).value) is float
    assert type((2.0 * meter).value) is float
    assert meter**2 is meter
    assert representation(1) == "integer"
    assert representation(1.0) == "floating"

    for invalid in (
        lambda: float_hex(1),
        lambda: select((1.0, 2.0), 1.0),
        lambda: select((1.0, 2.0), True),
        lambda: meter**2.0,
        lambda: meter**True,
    ):
        try:
            invalid()
        except (AttributeError, TypeError):
            pass
        else:
            raise AssertionError("Expected an incompatible representation")
