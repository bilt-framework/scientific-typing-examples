# Numeric types

Python allows an `int` where a `float` is annotated, even though an integer isn't a float at runtime. And `bool` is a subclass of `int`.

This matters in Bilt when we're constructing scalar quantities, selecting array elements or raising dimensioned units to integer powers. See [Bilt's quantity annotations](https://github.com/bilt-framework/bilt/blob/main/docs/api/quantity-annotations.md), [unit arithmetic](https://github.com/bilt-framework/bilt/blob/main/docs/api/units.md) and the scalar constructor tests in [Bilt #556](https://github.com/bilt-framework/bilt/pull/556).

A few things we'd like to express:

- Accept integers and floats as input while guaranteeing an actual float after normalisation.
- Distinguish discrete integer indices or powers from continuous values, and optionally exclude booleans.
- Overload on the actual numerical representation without the special int-to-float assignability rule causing overlap.

[example.py](example.py) shows these issues using ordinary Python types. The exact-index and exact-exponent guards are toy requirements, not claims about Bilt's current bool handling. The separate CYOF scalar/tensor regression is covered in [scalar_tensor](../scalar_tensor); this is a broader typing issue, not a second confirmed CYOF bug.

The normalisation workaround already works. The question is whether we could express exact numeric types without a wrapper or a runtime check, while retaining the usual convenient numerical annotations elsewhere.

From the repo root:

```sh
python examples/numeric_types/example.py
pyrefly check examples/numeric_types/example.py
```
