# Scientific typing examples

Some small examples of things we'd like to be able to express with Python's type system when writing scientific software. These are motivated by work on [Bilt](https://github.com/bilt-framework/bilt) and [this discussion on Pyrefly](https://github.com/pyrefly-org/pyrefly/discussions/5524), but aren't specific to Bilt.

## Named axes

See [examples/named_axes.py](examples/named_axes.py). We're interested in typing the logical domain of an array independently of the order of its axes. In particular, can we infer the union of two domains when broadcasting, and remove an axis when reducing?

The example just models axis names, not the underlying numerical array. It uses Python 3.12+ and has no dependencies.

```sh
python examples/named_axes.py
pyrefly check examples/named_axes.py
```

The typing examples deliberately include calls that should be rejected today, calls we'd like to be accepted, and `reveal_type` calls where we'd like more precise inference. A clean type-check is not the goal. The comments describe the desired behaviour, not measured results for a particular checker version.
