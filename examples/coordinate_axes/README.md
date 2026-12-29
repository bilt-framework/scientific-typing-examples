# Coordinate alignment

Two location tensors each have two entries. London and Paris in reverse order are compatible. Berlin and Rome are a different domain. Adding by position would silently produce the wrong sums.

The [example](example.py) aligns the right operand to the left, rejects duplicate labels and checks equality of label sets. A literal axis type rules out a route tensor. A union of allowed cities constrains individual labels but says nothing about which cities are present or how often. Could we infer an unordered set for literal inputs and check dynamic inputs at runtime?

This models one axis from [Bilt's coordinate connectivity preview](https://github.com/bilt-framework/bilt/blob/0.6.0rc1/docs/preview-features/coordinate-connectivity.md). Tuples of pairs keep duplicates visible before conversion to a dictionary.

Run `python examples/coordinate_axes/example.py` from the repository root.
