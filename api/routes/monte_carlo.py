from fastapi import APIRouter, HTTPException

from api.schemas.requests import MonteCarloRequest
from api.schemas.responses import MonteCarloResponse
from core.dimension_estimation import estimate_dimension
from core.geodesics import longest_chain_union
from core.spacetime import add_interval_endpoints
from core.statistics import summarize
from core.sprinkling import SprinklingLimitExceeded, poisson_sprinkle

router = APIRouter(tags=["Monte Carlo"])


@router.post("/monte-carlo", response_model=MonteCarloResponse)
def monte_carlo(request: MonteCarloRequest) -> dict[str, object]:
    estimates: list[float] = []
    chain_lengths: list[float] = []
    undefined = 0
    for trial in range(request.trials):
        trial_seed = (request.seed + trial) % (2**32)
        try:
            points = poisson_sprinkle(
                request.expected_points,
                request.duration,
                trial_seed,
                max_points=160,
            )
        except SprinklingLimitExceeded as error:
            raise HTTPException(status_code=413, detail=str(error)) from error
        result = estimate_dimension(points)
        interval_points = add_interval_endpoints(points, request.duration)
        chain_lengths.append(float(longest_chain_union(interval_points)["length"]))
        if result["defined"]:
            estimates.append(float(result["value"]))
        else:
            undefined += 1
    return {
        "dimension_estimates": estimates,
        "summary": summarize(estimates),
        "longest_chain_lengths": chain_lengths,
        "chain_length_summary": summarize(chain_lengths),
        "undefined_trials": undefined,
        "metadata": {
            "expected_points_per_trial": request.expected_points,
            "trials_requested": request.trials,
            "starting_seed": request.seed,
            "seed_increment": 1,
            "seed_modulus": 2**32,
            "method": "Independent Poisson sprinklings; undefined dimension estimates are counted, not imputed.",
        },
    }
