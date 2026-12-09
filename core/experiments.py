from core.causal_relations import relation_matrix
from core.dimension_estimation import estimate_dimension
from core.graph_analysis import relation_count
from core.sprinkling import DEFAULT_MAX_SPRINKLED_POINTS, poisson_sprinkle


def run_trial(
    expected_points: int,
    duration: float,
    seed: int,
    max_points: int = DEFAULT_MAX_SPRINKLED_POINTS,
) -> dict[str, object]:
    points = poisson_sprinkle(expected_points, duration, seed, max_points)
    relations = relation_count(relation_matrix(points))
    dimension = estimate_dimension(points)
    return {
        "points": points,
        "expected_points": expected_points,
        "event_count": len(points),
        "relations": relations,
        "dimension_estimate": dimension,
    }
