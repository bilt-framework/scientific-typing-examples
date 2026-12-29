# Scientific typing examples

Small executable problems in scientific Python typing. These are motivated by work on [Bilt](https://github.com/bilt-framework/bilt) and [this discussion on Pyrefly](https://github.com/pyrefly-org/pyrefly/discussions/5524), but aren't specific to Bilt.

## Named axes and Pyrefly

Can a function accept either axis order and still preserve positional shape information when extracting the underlying array? The [design note](named-axis-design.md) compares two representations and proposes compact ways to display the result.

1. Begin with [named axes](examples/named_axes) for domain requirements and reductions.
2. Follow [axis layout](examples/axis_layout) through transposition and positional array extraction.
3. Explore [scalar and tensor inputs](examples/scalar_tensor) and how these operations compose in the aviation example below.

Related examples in [#9](https://github.com/bilt-framework/scientific-typing-examples/pull/9) and [#10](https://github.com/bilt-framework/scientific-typing-examples/pull/10) cover coordinate alignment and mesh connectivity.

## Worked example — [aviation emissions](examples/combined)

```python
total = (distance * intensity * factor).sum("route")
```

Distance varies by route and fuel intensity by scenario. A scalar emissions factor converts fuel mass to CO₂ mass. Can a checker infer CO₂ mass by scenario, and reject a reduction over a missing axis?

## Examples

- [Absolute quantities](examples/absolute_quantities) explores temperature readings and differences.
- [Coordinate axes](examples/coordinate_axes) aligns labelled data and checks membership.
- [Named axes](examples/named_axes): domain requirements, broadcasting and reductions.
- [Physical dimensions](examples/physical_dimensions): unit compatibility and dimensional arithmetic.
- [Scalar/tensor polymorphism](examples/scalar_tensor): pointwise lifting and preserving scalar inference.
- [Elastic rod connectivity](examples/connectivity) gathers displacements and assembles forces.
- [Tagged dimensions](examples/tagged_dimensions): distinguish physically equivalent but semantically different quantities.

Supplementary example

- [Numeric types](examples/numeric_types): integer/float assignability and exact representations.

Each folder is self-contained and has a small runtime example and typing examples. We deliberately include some expressions that should be rejected by a type checker, and some that we'd like to be inferred more precisely.

## What works already?

Pyrefly 1.5.3 can already do signed integer arithmetic for physical dimensions, including products, division and integer powers. The remaining gaps are interpreting existing runtime metadata statically, named-domain operations, tagged-factor arithmetic and expressing how these compose.

For Bilt, we'd like to retain `Annotated[Quantity, LENGTH / TIME]` and runtime dimension/domain objects, without generated types or stubs. The handwritten experimental stubs here are just small tests of the checker.

See [results.md](results.md) for the observed behaviour and the cases we'd like to support.

## Running the examples

Python 3.12+; no runtime dependencies. From the repo root:

```sh
for example in examples/*/example.py; do python "$example" || exit 1; done
python -m pip install pyrefly==1.5.3 pyrefly-shape-extensions==1.5.3
python check_diagnostics.py
```

Run `pyrefly check` to see the raw diagnostics. CI compares them with inline `# check:` expectations. An unmarked line must pass. A diagnostic name marks a rejection, `false-positive` marks a valid expression rejected today and `missed` records an invalid expression that currently passes. A `revealed type:` expectation records the current inference alongside the desired result. Review any change, including improvements, before updating expectations.
