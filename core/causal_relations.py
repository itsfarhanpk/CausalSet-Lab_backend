from typing import Any

import numpy as np

from core.spacetime import coordinates


def relation_matrix(points: list[dict[str, Any]]) -> np.ndarray:
    """Return strict timelike precedence; null-separated random pairs have measure zero."""
    t, x = coordinates(points)
    dt = t[None, :] - t[:, None]
    dx = x[None, :] - x[:, None]
    return dt > np.abs(dx)


def hasse_matrix(relations: np.ndarray) -> np.ndarray:
    """Remove transitive edges to obtain the Hasse diagram of the finite poset."""
    reduced = relations.copy()
    count = len(relations)
    for intermediate in range(count):
        reduced &= ~(relations[:, intermediate, None] & relations[intermediate, None, :])
    np.fill_diagonal(reduced, False)
    return reduced


def edge_list(matrix: np.ndarray) -> list[list[int]]:
    return [[int(source), int(target)] for source, target in np.argwhere(matrix)]
