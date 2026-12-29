# Absolute quantities

Subtract two temperature readings and you get a temperature difference. Add that difference to a reading and you get another reading. Adding two readings or subtracting a reading from a difference has no meaning in this model.

All of these values have the same physical dimension. The distinction is between points and displacements in an affine space. The [example](example.py) uses two concrete classes and overloads on a shared Celsius scale. It omits unit conversion.

[Bilt's units](https://github.com/bilt-framework/bilt/blob/0.6.0rc1/docs/api/units.md) distinguish `absolute_celsius` from `celsius`. Could a checker recover these rules from `Annotated[Quantity, TEMPERATURE, ABSOLUTE]` and `Annotated[Quantity, TEMPERATURE]` without separate classes for every dimension?

Run `python examples/absolute_quantities/example.py` from the repository root.
