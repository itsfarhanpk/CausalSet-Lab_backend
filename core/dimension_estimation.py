import math
from typing import Any

from core.causal_relations import relation_matrix
from core.graph_analysis import relation_count


def expected_relation_fraction(dimension: float) -> float:
    """Myrheim-Meyer expectation for a Poisson sprinkling in a flat Alexandrov interval."""
    log_value = (
        math.lgamma(dimension + 1)
        + math.lgamma(dimension / 2)
        - math.log(2)
        - math.lgamma(1.5 * dimension)
    )
    return math.exp(log_value)


def estimate_dimension(points: list[dict[str, Any]]) -> dict[str, Any]:
    count = len(points)
    possible = count * (count - 1) / 2
    relations = relation_count(relation_matrix(points))
    fraction = relations / possible if possible else 0.0
    low, high = 1.0, 10.0
    low_fraction = expected_relation_fraction(low)
    high_fraction = expected_relation_fraction(high)

    if fraction <= 0 or fraction > low_fraction:
        return {
            "value": None,
            "defined": False,
            "reason": "Observed relation fraction is outside the invertible range [f(10), 1].",
            "relation_fraction": fraction,
            "relations": relations,
            "possible_pairs": int(possible),
        }
    if fraction < high_fraction:
        return {
            "value": None,
            "defined": False,
            "reason": "Observed relation fraction is below the estimator's dimension-10 range.",
            "relation_fraction": fraction,
            "relations": relations,
            "possible_pairs": int(possible),
        }

    for _ in range(64):
        midpoint = (low + high) / 2
        if expected_relation_fraction(midpoint) > fraction:
            low = midpoint
        else:
            high = midpoint
    return {
        "value": (low + high) / 2,
        "defined": True,
        "reason": None,
        "relation_fraction": fraction,
        "relations": relations,
        "possible_pairs": int(possible),
    }
