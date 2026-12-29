# Physical dimensions

Based on [Bilt's units API](https://github.com/bilt-framework/bilt/blob/main/docs/guide/units.md). A quantity is constructed as `5.0 * kilometer`, and `convert_to(meter)` changes the unit, not the dimension.

- [example.py](example.py): `Annotated` metadata can express a dimension but normal typing doesn't check it. Generics with literal exponents can check addition and conversion, but can't generally compute new exponents for division or powers.
- [pyrefly_example.py](pyrefly_example.py) and [pyrefly_units.pyi](pyrefly_units.pyi): an experiment using Pyrefly's [symbolic integer arithmetic](https://pyrefly.org/en/docs/tensor-shapes-reference/). The exponents are signed, not array shapes.

Only mass, length and time are modelled here. Bilt supports more base dimensions, tags, absolute quantities and dimensionless quantities; those are separate examples. Bilt supports integer powers of dimensioned quantities, so fractional roots aren't included.

From the repo root (install the pinned checker dependencies as described in the [repo README](../../README.md)):

```sh
python examples/physical_dimensions/example.py
pyrefly check examples/physical_dimensions/example.py examples/physical_dimensions/pyrefly_example.py
```

The handwritten Pyrefly stub is a static-only experiment, not a runtime unit library or a proposed generated-stub integration. We'd like the checker to interpret existing declarations such as `Annotated[Quantity, LENGTH / TIME]` directly, using a library-defined mechanism.

## Equation compatibility

The static fixture compares kinetic energy with momentum. The assignment to an explicitly typed energy fails, but `energy == momentum` passes. Equality is a general comparison in Python. In a Bilt equation it declares a physical relationship, so the operands must have compatible dimensions. This is an additional constraint for the equation context.
