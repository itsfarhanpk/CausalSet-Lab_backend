from typing import Any

from core.geodesics import longest_chain_union
from core.spacetime import add_interval_endpoints


def geodesic_thickness(
    random_points: list[dict[str, Any]],
    duration: float,
    statistic: str,
) -> dict[str, Any]:
    """Measure the mean radial distance of all LMC elements in one sprinkling."""
    points = add_interval_endpoints(random_points, duration)
    union = longest_chain_union(points)
    source, target = 0, len(points) - 1
    lmc_nodes = [int(index) for index in union["nodes"]]
    interior = [points[index] for index in lmc_nodes if index not in (source, target)]
    if statistic == "middle_third":
        interior = [
            point
            for point in interior
            if duration / 3 <= float(point["t"]) <= 2 * duration / 3
        ]

    distances = [abs(float(point["x"])) for point in interior]
    return {
        "points": points,
        "lmc_nodes": lmc_nodes,
        "lmc_edges": union["edges"],
        "longest_chain_length": int(union["length"]),
        "lmc_element_count": len(
            [index for index in lmc_nodes if index not in (source, target)]
        ),
        "measurement_element_count": len(distances),
        "thickness": sum(distances) / len(distances) if distances else None,
        "statistic": statistic,
        "undefined_reason": (
            "No interior longest-chain elements fall in the selected measurement region."
            if not distances
            else None
        ),
    }
