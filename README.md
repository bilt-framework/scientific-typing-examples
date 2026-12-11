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

## Physical dimensions

See [examples/physical_dimensions.py](examples/physical_dimensions.py). This follows [Bilt's units API](https://github.com/bilt-framework/bilt/blob/main/docs/guide/units.md): a quantity is constructed as `5.0 * kilometer`, and `convert_to(meter)` changes the unit, not the dimension.

- `Annotated` metadata can express a dimension but normal typing doesn't check it.
- Generics with literal exponents can check addition and conversion, but can't generally compute new exponents for division or powers.
- [examples/pyrefly_unit_examples.py](examples/pyrefly_unit_examples.py) and [its stub](examples/pyrefly_units.pyi) try Pyrefly's [symbolic integer arithmetic](https://pyrefly.org/en/docs/tensor-shapes-reference/) for this instead. The exponents are signed, not array shapes. This is an experiment, not a claim that all the assertions work.

Only mass, length and time are modelled here. Bilt supports more base dimensions, tags, absolute quantities and dimensionless quantities; those are separate examples. Bilt supports integer powers of dimensioned quantities, so fractional roots aren't included.

```sh
python examples/physical_dimensions.py
python -m pip install pyrefly==1.5.3 pyrefly-shape-extensions==1.4.0
pyrefly check examples/physical_dimensions.py examples/pyrefly_unit_examples.py
```
