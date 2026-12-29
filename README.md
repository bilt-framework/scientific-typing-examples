# Scientific typing examples

Ten small, executable examples of scientific Python typing problems from [Bilt](https://github.com/bilt-framework/bilt). Each runs independently using the Python standard library.

## Tensor domains and layout

Can a function accept either axis order and still preserve positional shape information when extracting the underlying array? The [design note](named-axis-design.md) explores this question from [Pyrefly discussion #5524](https://github.com/pyrefly-org/pyrefly/discussions/5524).

1. [Named axes](examples/named_axes) — broadcast by name and reduce over a required axis.
2. [Axis layout](examples/axis_layout) — track shape and strides through a transpose.
3. [Coordinate axes](examples/coordinate_axes) — align permuted labels and reject incompatible sets.
4. [Elastic rod connectivity](examples/connectivity) — gather nodal displacements and assemble forces.
5. [Scalar and tensor inputs](examples/scalar_tensor) — preserve scalar inference when lifting pointwise functions.

## Scientific quantities and numerical representations

- [Physical dimensions](examples/physical_dimensions) — check unit conversions, arithmetic and equation compatibility.
- [Tagged dimensions](examples/tagged_dimensions) — distinguish fuel mass from CO₂ mass.
- [Absolute quantities](examples/absolute_quantities) — distinguish temperature readings from differences.
- [Numeric types](examples/numeric_types) — explore when a numeric annotation guarantees a concrete representation.

## Composition

The [aviation emissions example](examples/combined) combines named broadcasting, tagged quantities and reduction.

```python
total = (distance * intensity * factor).sum("route")
```

Distance varies by route and fuel intensity by scenario. The scalar factor converts fuel mass to CO₂ mass. Can a checker infer CO₂ mass by scenario and reject a reduction over a missing axis?

See [the results](results.md) for what Pyrefly can infer today, where the example signatures lose information and which operations might benefit from checker support.

## Running the examples

Python 3.12+; no runtime dependencies. From the repo root:

```sh
for example in examples/*/example.py; do python "$example" || exit 1; done
python -m pip install pyrefly==1.5.3 pyrefly-shape-extensions==1.5.3
python check_diagnostics.py
```

Run `pyrefly check` to see the raw diagnostics. CI compares them with inline `# check:` expectations. An unmarked line must pass. A diagnostic name marks a rejection, `false-positive` marks a valid expression rejected today and `missed` records an invalid expression that currently passes. A `revealed type:` expectation records the current inference alongside the desired result. Review any change, including improvements, before updating expectations.
