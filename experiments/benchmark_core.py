"""Time the bounded relation and Hasse calculations for local development."""

import json
from time import perf_counter

from core.causal_relations import hasse_matrix, relation_matrix
from core.sprinkling import poisson_sprinkle


def benchmark(n_points: int, seed: int = 2026) -> dict[str, float | int]:
    points = poisson_sprinkle(n_points, 1.0, seed)
    start = perf_counter()
    relations = relation_matrix(points)
    relation_seconds = perf_counter() - start

    start = perf_counter()
    covers = hasse_matrix(relations)
    hasse_seconds = perf_counter() - start

    return {
        "n_points": n_points,
        "relation_count": int(relations.sum()),
        "hasse_edge_count": int(covers.sum()),
        "relation_seconds": relation_seconds,
        "hasse_seconds": hasse_seconds,
    }


if __name__ == "__main__":
    print(json.dumps([benchmark(size) for size in (120, 250, 300)], indent=2))
