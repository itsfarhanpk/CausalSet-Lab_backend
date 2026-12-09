from fastapi import APIRouter, HTTPException

from api.schemas.requests import SprinklingRequest
from api.schemas.responses import SimulationResponse, SprinklingResponse
from core.experiments import run_trial
from core.spacetime import interval_volume
from core.sprinkling import SprinklingLimitExceeded, poisson_sprinkle

router = APIRouter(tags=["simulations"])


@router.post("/sprinkling", response_model=SprinklingResponse)
def sprinkling(request: SprinklingRequest) -> dict[str, object]:
    try:
        points = poisson_sprinkle(
            request.expected_points,
            request.duration,
            request.seed,
        )
    except SprinklingLimitExceeded as error:
        raise HTTPException(status_code=413, detail=str(error)) from error
    return {
        "points": points,
        "metadata": {
            "dimension": "1+1D",
            "duration": request.duration,
            "seed": request.seed,
            "expected_points": request.expected_points,
            "n_points": len(points),
            "spacetime_volume": interval_volume(request.duration),
            "density": request.expected_points / interval_volume(request.duration),
            "method": "Poisson-distributed event count; conditional event locations are uniform in null coordinates u=t+x and v=t-x.",
        },
    }


@router.post("/simulation", response_model=SimulationResponse)
def simulation(request: SprinklingRequest) -> dict[str, object]:
    try:
        result = run_trial(
            request.expected_points,
            request.duration,
            request.seed,
        )
    except SprinklingLimitExceeded as error:
        raise HTTPException(status_code=413, detail=str(error)) from error
    return {
        "points": result["points"],
        "relations": result["relations"],
        "dimension_estimate": result["dimension_estimate"],
        "metadata": {
            "dimension": "1+1D",
            "duration": request.duration,
            "seed": request.seed,
            "expected_points": request.expected_points,
            "n_points": result["event_count"],
            "spacetime_volume": interval_volume(request.duration),
            "density": request.expected_points / interval_volume(request.duration),
            "method": "Poisson process with uniform density in a flat Alexandrov interval.",
        },
    }
