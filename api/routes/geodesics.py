from fastapi import APIRouter, HTTPException

from api.schemas.requests import LongestChainsRequest
from api.schemas.responses import LongestChainsResponse
from core.geodesics import analyze_longest_chains, longest_chain_union
from core.spacetime import add_interval_endpoints
from core.sprinkling import SprinklingLimitExceeded, poisson_sprinkle

router = APIRouter(tags=["geodesics"])


@router.post("/longest-chains", response_model=LongestChainsResponse)
def longest_chains(request: LongestChainsRequest) -> dict[str, object]:
    try:
        points = poisson_sprinkle(
            request.expected_points,
            request.duration,
            request.seed,
            max_points=250,
        )
    except SprinklingLimitExceeded as error:
        raise HTTPException(status_code=413, detail=str(error)) from error
    interval_points = add_interval_endpoints(points, request.duration)
    chain = analyze_longest_chains(interval_points)
    union = longest_chain_union(interval_points)
    return {
        "points": interval_points,
        "chain": chain,
        "chain_edges": [
            [source, target]
            for source, target in zip(chain["nodes"], chain["nodes"][1:])
        ],
        "all_lmc_nodes": union["nodes"],
        "all_lmc_edges": union["edges"],
        "metadata": {
            "expected_points": request.expected_points,
            "n_points": len(points),
            "seed": request.seed,
            "all_lmc_element_count": len(union["nodes"]),
            "longest_chain_length": union["length"],
        },
    }
