"""Gather nodal displacements and assemble element forces on an elastic rod."""

from dataclasses import dataclass
from typing import Literal, assert_type
from unittest import TestCase

type Node = Literal["node"]
type Element = Literal["element"]
type Length = Literal["m"]
type Dimensionless = Literal["1"]
type Force = Literal["N"]


@dataclass(frozen=True)
class Field[Axis: str, Unit: str]:
    axis: Axis
    unit: Unit
    values: dict[str, float]


@dataclass(frozen=True)
class Links[Source: str, Target: str]:
    source: Source
    target: Target
    references: dict[str, str]

    def gather[U: str](self, field: Field[Target, U]) -> Field[Source, U]:
        if field.axis != self.target:
            raise ValueError("Wrong target axis")
        if not set(self.references.values()) <= field.values.keys():
            raise ValueError("Unknown target coordinate")
        return Field(self.source, field.unit, {
            s: field.values[t] for s, t in self.references.items()
        })

    def grouped_sum[U: str](
        self, field: Field[Source, U], into: set[str]
    ) -> Field[Target, U]:
        if field.axis != self.source or field.values.keys() != self.references.keys():
            raise ValueError("Wrong source domain")
        totals = dict.fromkeys(into, 0.0)
        for s, t in self.references.items():
            if t not in totals:
                raise ValueError("Unknown destination")
            totals[t] += field.values[s]
        return Field(self.target, field.unit, totals)


def strain(
    left: Field[Element, Length], right: Field[Element, Length],
    lengths: Field[Element, Length],
) -> Field[Element, Dimensionless]:
    if not (left.values.keys() == right.values.keys() == lengths.values.keys()):
        raise ValueError("Mismatched elements")
    if any(length <= 0 for length in lengths.values.values()):
        raise ValueError("Expected positive lengths")
    return Field("element", "1", {
        e: (right.values[e] - left.values[e]) / length
        for e, length in lengths.values.items()
    })


if __name__ == "__main__":
    # Two elements share n1. Element order is deliberately different.
    left: Links[Element, Node] = Links("element", "node", {"a": "n0", "b": "n1"})
    right: Links[Element, Node] = Links("element", "node", {"b": "n2", "a": "n1"})
    u: Field[Node, Length] = Field("node", "m", {"n0": 0, "n1": 0.001, "n2": 0.003})
    lengths: Field[Element, Length] = Field("element", "m", {"a": 1, "b": 2})

    start = assert_type(left.gather(u), Field[Element, Length])
    end = assert_type(right.gather(u), Field[Element, Length])
    epsilon = assert_type(strain(start, end, lengths), Field[Element, Dimensionless])
    assert epsilon.values == {"a": 0.001, "b": 0.001}

    # Axial rigidity EA = 10,000 N. Each stretched element pulls its ends together.
    tension = {e: 10_000 * eps for e, eps in epsilon.values.items()}
    positive: Field[Element, Force] = Field("element", "N", tension)
    negative: Field[Element, Force] = Field("element", "N", {e: -f for e, f in tension.items()})
    nodes = set(u.values)
    first = assert_type(left.grouped_sum(positive, nodes), Field[Node, Force])
    last = assert_type(right.grouped_sum(negative, nodes), Field[Node, Force])
    load = {n: first.values[n] + last.values[n] for n in nodes}
    assert load == {"n0": 10, "n1": 0, "n2": -10}
    assert sum(load.values()) == 0

    # Repeated references accumulate, unreferenced nodes receive zero.
    shared: Links[Element, Node] = Links("element", "node", {"a": "n1", "b": "n1"})
    assert shared.grouped_sum(positive, nodes).values == {"n0": 0, "n1": 20, "n2": 0}
    with TestCase().assertRaises(ValueError):
        left.gather(lengths)  # check: bad-argument-type
    with TestCase().assertRaises(ValueError):
        right.grouped_sum(u, nodes)  # check: bad-argument-type
    with TestCase().assertRaises(ValueError):
        right.grouped_sum(negative, {"n0", "n1"})  # check: missed
    with TestCase().assertRaises(ValueError):
        missing: Links[Element, Node] = Links("element", "node", {"a": "absent"})
        missing.gather(u)  # check: missed
    with TestCase().assertRaises(ValueError):
        partial: Field[Element, Force] = Field("element", "N", {"a": 10})
        left.grouped_sum(partial, nodes)  # check: missed
