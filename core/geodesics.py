from typing import Any

import numpy as np

from core.causal_relations import hasse_matrix, relation_matrix
from core.graph_analysis import longest_chain


def analyze_longest_chains(points: list[dict[str, Any]]) -> dict[str, Any]:
    chain = longest_chain(hasse_matrix(relation_matrix(points)))
    return {
        **chain,
        "interpretation": "A longest chain in this finite poset; it is not asserted to be a continuum geodesic.",
    }


def longest_chain_union(
    points: list[dict[str, Any]],
) -> dict[str, Any]:
    """Find every event and link that belongs to at least one source-target LMC."""
    hasse = hasse_matrix(relation_matrix(points))
    count = len(points)
    if count < 2:
        return {"length": 0, "nodes": [], "edges": []}

    forward = [1] * count
    for source in range(count):
        for target in np.flatnonzero(hasse[source]):
            forward[int(target)] = max(forward[int(target)], forward[source] + 1)

    backward = [1] * count
    for target in range(count - 1, -1, -1):
        for source in np.flatnonzero(hasse[:, target]):
            backward[int(source)] = max(backward[int(source)], backward[target] + 1)

    length = forward[-1]
    on_any_longest_chain = [
        forward[index] + backward[index] - 1 == length
        for index in range(count)
    ]
    nodes = [index for index, included in enumerate(on_any_longest_chain) if included]
    edges = [
        [int(source), int(target)]
        for source, target in np.argwhere(hasse)
        if on_any_longest_chain[int(source)]
        and on_any_longest_chain[int(target)]
        and forward[int(source)] + backward[int(target)] == length
    ]
    return {"length": length, "nodes": nodes, "edges": edges}
