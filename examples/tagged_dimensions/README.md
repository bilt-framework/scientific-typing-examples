# Tagged dimensions

Bilt supports [tagged dimensions](https://github.com/bilt-framework/bilt/blob/main/docs/api/units.md) using `Metadata`. E.g. `2.0 * kilogram * hydrogen` and `20.0 * kilogram * co2` both measure mass, but we shouldn't be able to add them or convert directly between them.

This is useful for fuel and emissions calculations. A factor with units kg CO2 / kg hydrogen cancels the hydrogen tag when multiplied by a hydrogen mass, leaving kg CO2. The underlying SI exponents of the factor cancel, but its tagged dimension is not dimensionless until the tags are stripped.

[example.py](example.py) models only mass, in kilograms, and tags attached to that mass. The factor of 10 is just a made-up number to demonstrate the algebra, not an emissions estimate. The `tagged_mass` helper is a toy typing workaround, not a Bilt API.

With generic parameters we can distinguish two known tagged quantities. What we'd like to express is the propagation of an arbitrary map of tagged factors and signed exponents through multiplication and division, including cancellation and explicit metadata stripping. Unlike a fixed SI dimension vector, the set of tag keys isn't fixed.

Bilt puts tags into the dimension (`Annotated[Quantity, MASS * fuel]`), rather than attaching separate annotation metadata. Ordinary Python typing doesn't enforce those declarations.

```sh
python examples/tagged_dimensions/example.py
pyrefly check examples/tagged_dimensions/example.py
```
