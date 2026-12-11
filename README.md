# Scientific typing examples

Some small examples of things we'd like to be able to express with Python's type system when writing scientific software. These are motivated by work on [Bilt](https://github.com/bilt-framework/bilt) and [this discussion on Pyrefly](https://github.com/pyrefly-org/pyrefly/discussions/5524), but aren't specific to Bilt.

## Named axes

See [examples/named_axes.py](examples/named_axes.py). A few things we'd like to type:

- axis objects constructed from names, with extents bound separately
- broadcasting by name, including checking that shared axes have compatible extents
- exact logical domains (irrespective of axis order) vs minimum domains (additional axes allowed)
- reductions that remove an axis and reject missing axes

This follows the ideas in [Bilt's tensor guide](https://github.com/bilt-framework/bilt/blob/main/docs/guide/dimensions-domains-and-tensors.md). The toy only models axis metadata, not numerical data or symbolic equations. Its result order is left-to-right; in Bilt this is determined by the evaluation's axis binding order.

Requires Python 3.12+ and no runtime dependencies.

```sh
python examples/named_axes.py
pyrefly check examples/named_axes.py
```

A clean type-check is not the goal. The comments describe what we'd like the checker to infer or reject. In particular, `Annotated` is used here as a placeholder for expressing minimum domains; ordinary type checkers don't enforce this metadata.
