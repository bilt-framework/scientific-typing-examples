"""Static-only experiment using Pyrefly's experimental integer arithmetic."""
from __future__ import annotations

from typing import TYPE_CHECKING, assert_type

if TYPE_CHECKING:
    from .pyrefly_units import Quantity, kilogram, kilometer, meter, second

    distance = 5.0 * kilometer
    duration = 100.0 * second
    mass = 2.0 * kilogram

    assert_type(distance, "Quantity[0, 1, 0]")
    assert_type(distance.convert_to(meter), "Quantity[0, 1, 0]")
    speed = distance / duration
    assert_type(speed, "Quantity[0, 1, -1]")
    assert_type(distance**2, "Quantity[0, 2, 0]")
    assert_type(speed.convert_to(meter / second), "Quantity[0, 1, -1]")
    assert_type(mass * speed**2, "Quantity[1, 2, -2]")

    distance + duration  # Expected error: length + time.  # check: unsupported-operation
    distance.convert_to(second)  # Expected error: length to time.  # check: bad-argument-type

    def invalid(distance: Quantity[0, 1, 0], duration: Quantity[0, 0, 1]) -> Quantity[0, 1, 0]:
        return distance / duration  # Expected error: speed is not length.  # check: bad-return

    energy = 0.5 * mass * speed**2
    assert_type(energy, "Quantity[1, 2, -2]")
    momentum = mass * speed
    energy == 0.5 * mass * speed**2
    assert_type(energy, "Quantity[1, 2, -2]")
    energy == momentum  # Incompatible equation.  # check: missed
    assert_type(energy, "Quantity[1, 2, -2]")
    wrong_energy: Quantity[1, 2, -2] = momentum  # check: bad-assignment
