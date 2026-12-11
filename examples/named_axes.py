"""Typing logical domains rather than positional array shapes."""

from typing import Literal, reveal_type

type Time = Literal["time"]
type Location = Literal["location"]
type Scenario = Literal["scenario"]


class Tensor[*Axes]:
    """Just the axes of a tensor, with no numerical data."""

    def __init__(self, axes: tuple[*Axes]) -> None:
        self.axes = axes

    def __mul__[*Other](
        self, other: "Tensor[*Other]"
    ) -> "Tensor[*tuple[object, ...]]":
        # Named broadcasting takes the union, preserving left-to-right order.
        return Tensor(tuple(dict.fromkeys((*self.axes, *other.axes))))

    def mean(self, *, over: object) -> "Tensor[*tuple[object, ...]]":
        if over not in self.axes:
            raise ValueError(f"Unknown axis: {over}")
        return Tensor(tuple(axis for axis in self.axes if axis != over))


def needs_time(x: Tensor[Time]) -> None:
    pass


def needs_time_location(x: Tensor[Time, Location]) -> None:
    pass


def typing_examples(
    t: Tensor[Time],
    x: Tensor[Location],
    tx: Tensor[Time, Location],
    xt: Tensor[Location, Time],
    s: Tensor[Scenario],
) -> None:
    # This much we can express with existing generics.
    needs_time(t)  # OK
    needs_time(x)  # Expected error: wrong axis

    # Same logical domain, different physical axis order.
    needs_time_location(tx)  # OK
    needs_time_location(xt)  # We'd like this to work for logical domains.

    # We'd like the type of the result to be computed from both inputs.
    reveal_type(t * x)   # Want: Tensor[Time, Location]
    reveal_type(tx * t)  # Want: Tensor[Time, Location], not a duplicate Time
    reveal_type(tx * s)  # Want: Tensor[Time, Location, Scenario]

    # The result depends on the value passed as the axis.
    reveal_type(tx.mean(over="time"))      # Want: Tensor[Location]
    reveal_type(tx.mean(over="location"))  # Want: Tensor[Time]
    tx.mean(over="scenario")  # Should be a static error; currently allowed.


if __name__ == "__main__":
    t = Tensor(("time",))
    x = Tensor(("location",))
    tx = t * x

    assert tx.axes == ("time", "location")
    assert (tx * t).axes == tx.axes
    assert set((x * t).axes) == set(tx.axes)
    assert tx.mean(over="time").axes == ("location",)
    assert tx.mean(over="location").axes == ("time",)
    try:
        tx.mean(over="scenario")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected an unknown axis to be rejected")
