# One domain, two layouts

A matrix holds 12 times at 50 locations. Transposing it changes which position indexes time. A function that averages over time should accept either order. A kernel expecting 12 rows and 50 columns should reject the transposed array.

The [example](example.py) stores metadata only. Strides count elements. Transpose returns a view description, and `.values` drops names while preserving positional shape and strides. Reductions and broadcasting predict output shapes without allocating arrays.

| Expression | Ordered axes | Shape | Strides |
| --- | --- | --- | --- |
| `a` | time, location | (12, 50) | (50, 1) |
| `b = a.transpose()` | location, time | (50, 12) | (1, 50) |
| `b.values` | unnamed | (50, 12) | (1, 50) |
| Mean of either over time | location | (50,) | unspecified |
| Broadcast a over four scenarios | time, location, scenario | (12, 50, 4) | unspecified |

A square matrix shows why the distinction matters even when the shape looks unchanged.

## What Pyrefly sees

The fixed-rank signatures carry a symbolic time extent `T` through transposition to `Array[Fifty, T]`. The ordered signature for `needs_time_location` rejects the transposed input even though the runtime test accepts it. This is a limitation of that signature. Enumerating both permutations would work at rank two.

| Shape query | Inferred today | Desired on success |
| --- | --- | --- |
| Remove time | `tuple[int]` | `(50,)` |
| Broadcast with location of unknown size | `tuple[int, ...]` | `(12, 50)` |
| Broadcast with four scenarios | `tuple[int, ...]` | `(12, 50, 4)` |

These broad return types are explicit in the toy implementation. The [design question](../../named-axis-design.md) is how to express the general transformations behind them. Shared names require equal extents here, including when one extent is 1.

Run `python examples/axis_layout/example.py` and `python check_diagnostics.py` from the repository root with the [pinned checker](../../README.md#running-the-examples).
