# Pyrefly results

Historical baseline: [CI run for all six examples](https://github.com/bilt-framework/scientific-typing-examples/actions/runs/48784356904), Python 3.13, Pyrefly 1.5.3, shape extensions 1.4.0. All six runtime scripts passed. The checker intentionally reports errors, so the green CI status doesn't mean the examples type-check.

| Example | Works today | What we'd like to express |
| --- | --- | --- |
| [Absolute quantities](examples/absolute_quantities) | Overloads infer reading and difference results and reject two invalid operations. | Derive the same rules from runtime metadata. |
| [Coordinate axes](examples/coordinate_axes) | Reject an incompatible axis name. | Check uniqueness and exact coordinate sets while allowing permutations. |
| [Named axes](examples/named_axes) | Reject wrong explicitly declared axes. Preserve an explicitly typed axis name through construction. | Infer literal axis names and extents; compare logical domains independently of order; check minimum domains and shared extents; compute named union and reduction. |
| [Physical dimensions](examples/physical_dimensions) | Ordinary generics reject incompatible addition and conversion. The Pyrefly-specific signed integer stub passes all seven `assert_type` checks (including velocity, area and energy) and rejects the three original errors and the new momentum assignment, while accepting the incompatible equality. | The integer algebra itself appears sufficient for fixed SI exponents. Interpret runtime dimension objects in existing `Annotated` declarations directly, without generated types or stubs. |
| [Scalar/tensor](examples/scalar_tensor) | Concrete scalar construction preserves the magnitude type; binary overloads infer scalar or tensor results. | Express generic pointwise lifting over arbitrary input domains and preserve output representation without enumerating overloads. |
| [Connectivity](examples/connectivity) | Preserve units while changing axes and reject reversed map use. | Check that all source labels are covered and references resolve in the destination. |
| [Numeric types](examples/numeric_types) | Reject float indices and exponents; normalisation returns float. | Express exact numeric representations where needed: `float` accepts int, `int` accepts bool, and representation-specific overloads can give misleading results. |
| [Tagged dimensions](examples/tagged_dimensions) | Generic types distinguish known tags and reject incompatible addition/conversion. | Compute an arbitrary mapping of tagged factors to signed exponents, including cancellation and metadata stripping. |
| [Axis layout](examples/axis_layout) | Fixed-rank signatures preserve symbolic extents through transpose and array extraction. | Accept either order for a logical domain, retain positional order for arrays and compute precise shapes for named operations. |
| [Combined](examples/combined) | Reject known mismatched quantity types; reduction preserves the declared dimension. | Infer dimensions and named domains together; a valid computed result currently loses too much information to satisfy its declared type. |

These results distinguish limitations of ordinary Python typing or our broad toy signatures from features missing in Pyrefly. In particular the physical-dimension stub is a working Pyrefly-specific experiment, not a feature request for integer arithmetic.

## Current checks

With Pyrefly and pyrefly-shape-extensions both at 1.5.3, the six original examples reproduce the pinned 1.4.0 extension results. Diagnostics include repeated invalid expressions in runtime tests. The comparison uses locations, diagnostic names and inferred types, so a matching total alone cannot pass CI.

## Bilt integration

We'd like to keep the existing declarations, e.g. `type Speed = Annotated[Quantity, LENGTH / TIME]`. The handwritten stubs demonstrate the underlying type arithmetic, not the proposed library API.

A follow-up [experiment in Bilt](https://github.com/bilt-framework/bilt/pull/644) confirmed the arithmetic with all eight base exponents using a generated static projection ([CI](https://github.com/bilt-framework/bilt/actions/runs/48786870021)). It passed the valid model and rejected assigning momentum to energy, adding length and time, and converting length to time. Bare equality between energy and momentum was not diagnosed. The PR closed without merging.

[Bilt 0.6.0rc1](https://github.com/bilt-framework/bilt/tree/0.6.0rc1/experiments/static_dimensions) includes a separate opt-in experiment and [CI workflow](https://github.com/bilt-framework/bilt/blob/0.6.0rc1/.github/workflows/static-dimensions.yml). It projects runtime aliases to stubs and checks a decorated equation. Its scope excludes tagged and absolute quantities and tensor domains. The public Bilt API still uses runtime metadata.

We'd prefer an opt-in mechanism for library authors to interpret runtime metadata in the checker and propagate it through operations, including dimensional compatibility in equality where appropriate. Bilt's own compiler remains authoritative for runtime validation and conservation.

## Questions for Pyrefly

- Could a library define how existing `Annotated` metadata and dimension expressions map to static constraints, without generating code or changing its runtime API?

- Could the existing transformation DSL operate on named axis records, with union, removal, membership and shared-extent checks?
- Could a similar mechanism compute sparse mappings of tagged factors to exponents?
- Can a library author combine these operations with shape-independent or pointwise lifting, without a proliferation of overloads?

Exact numeric representations are a separate Python typing question. We don't need to resolve that to make progress on named axes.
