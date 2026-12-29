# Elastic rod connectivity

Two elements, a and b, join three nodes. A displacement belongs to a node, but strain belongs to an element. How much of this change of domain can a type checker infer?

| Element | Left node | Right node | Length | Extension | Strain |
| --- | --- | --- | --- | --- | --- |
| a | n0 | n1 | 1 m | 1 mm | 0.001 |
| b | n1 | n2 | 2 m | 2 mm | 0.001 |

The [example](example.py) uses one map per endpoint. Each map associates an element with a node. The same map supports two directions of data movement.

- `left.gather(u)` reads nodal displacements at the left end of each element. It returns an element field in metres. Subtracting the left displacements from the right and dividing by element lengths gives dimensionless strain.
- `left.grouped_sum(positive, nodes)` adds element contributions at their left nodes. It returns a nodal field in newtons. Repeated references accumulate and untouched nodes receive zero.

With axial rigidity EA of 10,000 N both elements carry 10 N in tension. Each pulls its ends together. The two contributions at n1 cancel and the end nodes carry equal and opposite forces. The force balance assertion checks a physical property beyond the axis and unit types.

## Static and runtime checks

`Links[Element, Node]` fixes the direction of the references. Generic methods preserve the unit and change the axis. Pyrefly rejects gathering an element field or grouping a node field through these links. Missing labels, incomplete maps relative to the input field and unbound destinations require runtime checks here.

This is a one-dimensional, small-strain calculation with prescribed displacements. It illustrates [Bilt's coordinate connectivity preview](https://github.com/bilt-framework/bilt/blob/0.6.0rc1/docs/preview-features/coordinate-connectivity.md) using plain dictionaries. Units are literal labels and the strain signature is explicit. There is no general unit inference or equilibrium solver.

Run `python examples/connectivity/example.py` from the repository root.
