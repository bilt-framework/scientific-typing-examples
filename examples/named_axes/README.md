# Named axes

Based on [Bilt's tensor API](https://github.com/bilt-framework/bilt/blob/main/docs/guide/dimensions-domains-and-tensors.md).

We'd like to be able to:

- infer axis identity from an axis object, with extents bound separately;
- distinguish exact logical domains (irrespective of axis order) from minimum domains (additional axes allowed);
- broadcast by name, checking that shared axes have compatible extents;
- reduce over a named axis and infer the remaining axes.

[example.py](example.py) only models axis metadata, not numerical data or symbolic equations. Result order is left-to-right; in Bilt it's determined by the evaluation's axis binding order.

With ordinary Python generics we can distinguish axes, but a variadic tuple is ordered and can't compute the union or difference of arbitrary sets of axes. `Annotated` can express a minimum domain but normal typing doesn't enforce it.

From the repo root:

```sh
python examples/named_axes/example.py
pyrefly check examples/named_axes/example.py
```

The comments describe what we'd like the checker to infer or reject.
