# Scalar/tensor polymorphism

In Bilt a relationship can be written pointwise and evaluated over scalar or tensor inputs. See [quantity annotations](https://github.com/bilt-framework/bilt/blob/main/docs/api/quantity-annotations.md) and [the CYOF regression in Bilt #556](https://github.com/bilt-framework/bilt/pull/556).

Two related problems:

- A general `Quantity` has a magnitude of type `Number = float | Tensor`. Constructing a scalar quantity should retain the scalar type through unit conversion. The toy reproduces the original widened return type and Bilt's fix using a private concrete scalar type.
- A pointwise relationship should retain the domain of its inputs. A union return type loses that information. Overloads work for a fixed binary function, but we'd like to describe lifting an arbitrary scalar relationship over named domains without writing an overload for every combination.

The toy only evaluates scalars and tensors over one matching axis; Bilt supports broadcasting over different named axes and compiles symbolic equations. `Pointwise` here stands in for the model evaluation boundary, not the actual Bilt decorator API. Units in this example are time units only.

From the repo root:

```sh
python examples/scalar_tensor/example.py
pyrefly check examples/scalar_tensor/example.py
```

The intentional static error is in `calendar_year_broad`. The remaining assertions compare broad union types with precise concrete and overloaded return types.
