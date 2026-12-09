from fastapi import APIRouter, HTTPException

from api.schemas.requests import DimensionRequest
from api.schemas.responses import DimensionResponse
from core.dimension_estimation import estimate_dimension
from core.spacetime import interval_volume
from core.sprinkling import SprinklingLimitExceeded, poisson_sprinkle

router = APIRouter(tags=["dimension estimation"])


@router.post("/dimension-estimation", response_model=DimensionResponse)
def dimension_estimation(request: DimensionRequest) -> dict[str, object]:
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
        "estimate": estimate_dimension(points),
        "metadata": {
            "estimator": "Myrheim-Meyer relation fraction",
            "dimension_range": [1, 10],
            "expected_points": request.expected_points,
            "n_points": len(points),
            "seed": request.seed,
            "spacetime_volume": interval_volume(request.duration),
            "density": request.expected_points / interval_volume(request.duration),
            "warning": "Finite-sample estimate; no uncertainty interval is inferred from a single sprinkling.",
        },
    }
