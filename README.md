# Scientific typing examples

Some small examples of things we'd like to be able to express with Python's type system when writing scientific software. These are motivated by work on [Bilt](https://github.com/bilt-framework/bilt) and [this discussion on Pyrefly](https://github.com/pyrefly-org/pyrefly/discussions/5524), but aren't specific to Bilt.

## Examples

- [Named axes](examples/named_axes): domain requirements, broadcasting and reductions.
- [Physical dimensions](examples/physical_dimensions): unit compatibility and dimensional arithmetic.
- [Scalar/tensor polymorphism](examples/scalar_tensor): pointwise lifting and preserving scalar inference.
- [Numeric types](examples/numeric_types): integer/float assignability and exact representations.
- [Tagged dimensions](examples/tagged_dimensions): distinguish physically equivalent but semantically different quantities.
- [Combined example](examples/combined): propagate dimensions, tags and named domains together.

Each folder is self-contained and has a small runtime example and typing examples. We deliberately include some expressions that should be rejected by a type checker, and some that we'd like to be inferred more precisely.

## What works already?

Pyrefly 1.5.3 can already do signed integer arithmetic for physical dimensions, including products, division and integer powers. The remaining gaps are interpreting existing runtime metadata statically, named-domain operations, tagged-factor arithmetic and expressing how these compose.

For Bilt, we'd like to retain `Annotated[Quantity, LENGTH / TIME]` and runtime dimension/domain objects, without generated types or stubs. The handwritten experimental stubs here are just small tests of the checker.

See [results.md](results.md) for the observed behaviour and the cases we'd like to support.

## Running the examples

Python 3.12+; no runtime dependencies. From the repo root:

```sh
for example in examples/*/example.py; do python "$example" || exit 1; done
python -m pip install pyrefly==1.5.3 pyrefly-shape-extensions==1.4.0
pyrefly check
```

CI runs the runtime assertions and reports Pyrefly diagnostics. A clean type-check is not the goal.
