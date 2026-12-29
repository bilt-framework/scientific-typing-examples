"""Typing logical domains rather than positional array shapes."""

from collections.abc import Sequence
from dataclasses import dataclass
from unittest import TestCase
from typing import Annotated, Literal, reveal_type

type Time = Literal["time"]
type Location = Literal["location"]
type Scenario = Literal["scenario"]


@dataclass(frozen=True)
class Axis[Name: str]:
    name: Name


def axis[Name: str](name: Name) -> Axis[Name]:
    return Axis(name)


@dataclass(frozen=True)
class BoundAxis[Name: str, Size: int]:
    axis: Axis[Name]
    extent: Size


class Tensor[*Axes]:
    """Just the domain of a tensor, with no numerical data."""

    def __init__(self, axes: tuple[*Axes]) -> None:
        self.axes = axes

    def _by_name(self) -> dict[str, BoundAxis[str, int]]:
        result: dict[str, BoundAxis[str, int]] = {}
        for a in self.axes:
            # TypeVarTuple cannot be bounded to BoundAxis.
            if not isinstance(a, BoundAxis):
                raise TypeError("Expected a bound axis")
            if a.axis.name in result:
                raise ValueError(f"Duplicate axis: {a.axis.name}")
            result[a.axis.name] = a
        return result

    def __mul__[*Other](
        self, other: "Tensor[*Other]"
    ) -> "Tensor[*tuple[object, ...]]":
        axes = self._by_name()
        for name, a in other._by_name().items():
            if name in axes and axes[name].extent != a.extent:
                raise ValueError(f"Incompatible extents for {name}")
            axes[name] = a
        return Tensor(tuple(axes.values()))

    def require(self, over: Axis[str]) -> None:
        if over.name not in self._by_name():
            raise ValueError(f"Missing axis: {over.name}")

    def mean(self, over: Axis[str]) -> "Tensor[*tuple[object, ...]]":
        self.require(over)
        axes = self._by_name()
        del axes[over.name]
        return Tensor(tuple(axes.values()))


def tensor[Name: str](
    values: Sequence[float], *, over: Axis[Name]
) -> Tensor[BoundAxis[Name, int]]:
    return Tensor((BoundAxis(over, len(values)),))


time: Axis[Time] = axis("time")
location: Axis[Location] = axis("location")
scenario: Axis[Scenario] = axis("scenario")

type T3 = BoundAxis[Time, Literal[3]]
type T5 = BoundAxis[Time, Literal[5]]
type L2 = BoundAxis[Location, Literal[2]]
type S4 = BoundAxis[Scenario, Literal[4]]


def needs_exact_time(x: Tensor[T3]) -> None:
    pass


def needs_time_location(x: Tensor[T3, L2]) -> None:
    pass


def needs_time[*Axes](x: Annotated[Tensor[*Axes], time]) -> None:
    # Here the metadata means a minimum domain, not an exact domain.
    x.require(time)


def typing_examples(
    t: Tensor[T3],
    x: Tensor[L2],
    tx: Tensor[T3, L2],
    xt: Tensor[L2, T3],
    s: Tensor[S4],
    t5: Tensor[T5],
) -> None:
    # Want: Axis[Time]
    reveal_type(axis("time"))  # check: revealed type: Axis[str]
    # Want: Tensor[T3]
    reveal_type(tensor([1., 2., 3.], over=time))  # check: revealed type: Tensor[BoundAxis[Literal['time'], int]]

    needs_exact_time(t)  # OK
    needs_exact_time(x)  # check: bad-argument-type
    needs_time_location(tx)  # OK
    # Want: OK for logical domains
    needs_time_location(xt)  # check: false-positive bad-argument-type

    needs_time(tx)  # OK: extra axes are allowed
    needs_time(xt)  # OK: order doesn't matter
    # Want: static error, missing time
    needs_time(x)  # check: missed

    # Want: Tensor[T3, L2]
    reveal_type(t * x)  # check: revealed type: Tensor[*tuple[object, ...]]
    # Want: Tensor[T3, L2], no duplicate time axis
    reveal_type(tx * t)  # check: revealed type: Tensor[*tuple[object, ...]]
    # Want: Tensor[T3, L2, S4]
    reveal_type(tx * s)  # check: revealed type: Tensor[*tuple[object, ...]]
    # Want: static error, conflicting extents for time
    t * t5  # check: missed

    # Want: Tensor[L2]
    reveal_type(tx.mean(time))  # check: revealed type: Tensor[*tuple[object, ...]]
    # Want: static error, missing scenario
    tx.mean(scenario)  # check: missed


if __name__ == "__main__":
    t = tensor([1., 2., 3.], over=time)
    x = tensor([4., 5.], over=location)
    tx = t * x
    assert tx.axes == (BoundAxis(time, 3), BoundAxis(location, 2))
    assert (tx * t).axes == tx.axes
    assert set((x * t).axes) == set(tx.axes)
    assert tx.mean(time).axes == x.axes
    assert tx.mean(location).axes == t.axes
    needs_time(x * t)

    for invalid in (
        lambda: Tensor((BoundAxis(time, 3), BoundAxis(time, 5))).require(time),
        lambda: needs_time(x),
        lambda: tx.mean(scenario),
        lambda: t * tensor([1.] * 5, over=time),
    ):
        with TestCase().assertRaises(ValueError):
            invalid()
