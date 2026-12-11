# Putting it together

A small example of the sort of calculation we do in Bilt for aviation modelling:

- total distance flown per route (km)
- fuel intensity per scenario (kg fuel / km)
- a scalar emissions factor (kg CO2 / kg fuel)

Multiplying the first two gives fuel mass per route and scenario. Multiplying by the factor cancels the fuel tag and gives CO2 mass. Summing over routes gives CO2 mass per scenario.

| Expression | Dimension | Logical domain |
| --- | --- | --- |
| distance | Length | route |
| intensity | Fuel mass / length | scenario |
| factor | CO2 mass / fuel mass | empty |
| distance * intensity | Fuel mass | route, scenario |
| distance * intensity * factor | CO2 mass | route, scenario |
| emissions.sum(route) | CO2 mass | scenario |

In Bilt the pointwise relationship can be written without specifying the axes in the equation:

```python
from typing import Annotated
from bilt import Quantity, equation
from bilt.units import Metadata
from bilt.units.dimensions import LENGTH, MASS

fuel = Metadata("fuel")
co2 = Metadata("CO2")

type Distance = Annotated[Quantity, LENGTH]
type FuelIntensity = Annotated[Quantity, (MASS * fuel) / LENGTH]
type EmissionFactor = Annotated[Quantity, (MASS * co2) / (MASS * fuel)]
type CO2Mass = Annotated[Quantity, MASS * co2]

@equation
def emissions_relation(
    emissions: CO2Mass,
    distance: Distance,
    intensity: FuelIntensity,
    factor: EmissionFactor,
) -> bool:
    return emissions == distance * intensity * factor
```

This is the Bilt-style declaration for the relationship, not a complete executable Bilt model. See [units](https://github.com/bilt-framework/bilt/blob/main/docs/guide/units.md) and [domains](https://github.com/bilt-framework/bilt/blob/main/docs/guide/dimensions-domains-and-tensors.md).

[example.py](example.py) is a standalone toy which tracks just the metadata. It uses a fixed three-factor vector for brevity and an empty domain for scalars. Bilt uses a general tagged-factor algebra and distinct runtime scalar and tensor representations. Extents, coordinate alignment and actual numerical values are left to the earlier examples or Bilt itself.

What we'd like to express is a single generic operation that computes both a dimension and a domain. Named reductions change the domain without changing the dimension. A type checker should reject an invalid reduction, an incorrect physical dimension or an incorrect output domain, without enumerating combinations of units and axes.

```sh
python examples/combined/example.py
pyrefly check examples/combined/example.py
```
