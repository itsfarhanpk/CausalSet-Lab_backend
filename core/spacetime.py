from typing import Any

import numpy as np


def minkowski_interval(
    expected_points: int,
    duration: float,
    seed: int,
    max_points: int,
) -> list[dict[str, float | int]]:
    """Draw a Poisson point count, then sample that many events in the interval."""
    rng = np.random.default_rng(seed)
    count = int(rng.poisson(expected_points))
    if count > max_points:
        raise ValueError(
            f"Poisson sprinkling produced {count} events, exceeding the computation limit "
            f"of {max_points}; retry with a lower expected event count."
        )

    # Null coordinates u=t+x and v=t-x are independently uniform in [0,T].
    u = rng.uniform(0.0, duration, count)
    v = rng.uniform(0.0, duration, count)
    t = (u + v) / 2.0
    x = (u - v) / 2.0
    order = np.argsort(t, kind="stable")
    return [
        {"id": position, "t": float(t[index]), "x": float(x[index])}
        for position, index in enumerate(order)
    ]


def interval_volume(duration: float) -> float:
    """Return the spacetime volume T²/2 of a 1+1D Alexandrov interval."""
    return duration**2 / 2.0


def add_interval_endpoints(
    points: list[dict[str, float | int]],
    duration: float,
) -> list[dict[str, float | int]]:
    """Add the continuum interval endpoints as distinguished source and target events."""
    ordered = [{"t": 0.0, "x": 0.0}, *points, {"t": duration, "x": 0.0}]
    ordered.sort(key=lambda point: float(point["t"]))
    return [
        {"id": index, "t": float(point["t"]), "x": float(point["x"])}
        for index, point in enumerate(ordered)
    ]


def coordinates(points: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray]:
    t = np.asarray([point["t"] for point in points], dtype=float)
    x = np.asarray([point["x"] for point in points], dtype=float)
    return t, x
