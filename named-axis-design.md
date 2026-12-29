# What should survive a transpose?

A contribution to [Pyrefly discussion #5524](https://github.com/pyrefly-org/pyrefly/discussions/5524#discussioncomment-19568334) from the perspective of a scientific library author. The types below are illustrative. The [executable example](examples/axis_layout) uses ordinary Python generics.

## Proposed design principles

- Keep axis metadata in physical order so positional shape and strides remain available.
- Derive a logical domain by name when order is irrelevant.
- Preserve known and symbolic extents when other metadata is missing.
- Let libraries specify how operations align inputs and transform axes.
- Show the information relevant to a diagnostic and make the full records available on request.

## Two questions about the same tensor

A calculation needs time and location. A positional kernel needs 12 rows and 50 columns. Both accept the original tensor. After transposition only the first should accept it.

Preserve ordered axes on the value. Derive a logical domain by looking up each unique name and its extent, ignoring position and stride. Use that projection for a domain requirement. Globally equating the two tensor types would lose information needed by the kernel.

## Two candidate representations

Both describe a row-major matrix with strides measured in elements.

```python
Tensor[Shape[12, 50], Names[Time, Location], Strides[50, 1]]
Tensor[Axis[Time, 12, 50], Axis[Location, 50, 1]]
```

| Operation | Parallel tuples | Per-axis records |
| --- | --- | --- |
| Transpose a view | Apply the same permutation to every tuple | Permute whole records |
| Extract a positional array | Read shape and strides directly | Project sizes and strides in order |
| Reduce over time | Find the name and remove its position from each relevant tuple | Remove the matching record |
| Broadcast by name | Match names and check sizes at the associated positions | Join records by name and check shared sizes |
| Align coordinate labels | Keep a label tuple aligned with the names | Attach labels or a coordinate reference to each record |

Parallel tuples make shape-only operations straightforward. I'd start by testing per-axis records internally because a permutation then moves each name, size and stride together. Both approaches need library rules for output order, label alignment and allocation. A materialised reduction can have fresh strides. Copying the surviving input strides would be unsafe.

## Keep the common cases short

| User requirement | Possible display |
| --- | --- |
| Positional shape only | `Array[12, 50]` |
| Required names in either order | `Domain[Time, Location]` |
| Ordered names and sizes | `Tensor[Time[12], Location[50]]` |
| Symbolic time extent | `Tensor[Time[T], Location[50]]` |

Show stride or coordinate details on demand or when they explain a failure. For example, a shared-axis conflict could say “location has size 51, expected 50”. A positional mismatch could say “expected shape (12, 50), got (50, 12)”.

## What if an extent is unknown?

For a shared location axis this example requires equal sizes. Combining 50 with 51 fails. Combining 50 with a runtime integer requires a check and yields 50 on success. A symbolic size can be carried through a permutation without knowing its value. Two unrelated unknown sizes give no reason to assume equality before checking. The [coordinate example](examples/coordinate_axes) shows why even matching sizes may be insufficient.

The [rod example](examples/connectivity) adds a separate relationship between elements and nodes. Keep connectivity on the mapping value so several maps can connect the same domains.

## Questions for Pyrefly

- Could a library express an order-independent domain requirement while retaining the ordered input type for later shape extraction?
- Which projections and transformations could the shape DSL support without prescribing a library's alignment policy?
- Could users see only the metadata relevant to a diagnostic, with the full ordered records available on request?
