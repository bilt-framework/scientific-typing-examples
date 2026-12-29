"""Python's numeric annotations vs actual numeric representations."""

from dataclasses import dataclass
from unittest import TestCase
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


def typing_examples(value: float) -> None:
    reveal_type(identity(1))  # float, even though the runtime value is an int  # check: revealed type: float
    float_hex(1)  # Accepted statically; fails at runtime.  # check: missed

    select((1.0, 2.0), 1)  # OK
    select((1.0, 2.0), 1.0)  # Expected static error: float index  # check: bad-argument-type
    select((1.0, 2.0), True)  # Want: error for an exact integer index  # check: missed

    assert_type((2 * meter).value, float)
    assert_type((2.0 * meter).value, float)
    meter**2  # OK
    meter**2.0  # Expected static error: float exponent  # check: unsupported-operation
    meter**True  # Want: error for an exact integer exponent  # check: missed

    reveal_type(representation(value))  # check: revealed type: Literal['floating']
    # A variable annotated float can contain an int, so the second
    # overload cannot guarantee the actual runtime representation.


if __name__ == "__main__":
    assert type(identity(1)) is int
    assert select((1.0, 2.0), 1) == 2.0
    assert type((2 * meter).value) is float
    assert type((2.0 * meter).value) is float
    assert meter**2 is meter
    assert representation(identity(1)) == "integer"

    for invalid in (
        lambda: float_hex(1),
        lambda: select((1.0, 2.0), 1.0),  # check: bad-argument-type
        lambda: select((1.0, 2.0), True),
        lambda: meter**2.0,  # check: unsupported-operation
        lambda: meter**True,
    ):
        with TestCase().assertRaises((AttributeError, TypeError)):
            invalid()
