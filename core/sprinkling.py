from core.spacetime import minkowski_interval


DEFAULT_MAX_SPRINKLED_POINTS = 400


class SprinklingLimitExceeded(ValueError):
    """The Poisson draw exceeded a route's explicit computation budget."""


def poisson_sprinkle(
    expected_points: int,
    duration: float,
    seed: int,
    max_points: int = DEFAULT_MAX_SPRINKLED_POINTS,
) -> list[dict[str, float | int]]:
    try:
        return minkowski_interval(expected_points, duration, seed, max_points)
    except ValueError as error:
        raise SprinklingLimitExceeded(str(error)) from error
