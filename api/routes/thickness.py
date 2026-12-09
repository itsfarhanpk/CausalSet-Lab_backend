from fastapi import APIRouter, HTTPException

from api.schemas.requests import ThicknessRequest
from api.schemas.responses import ThicknessResponse
from core.statistics import summarize
from core.sprinkling import SprinklingLimitExceeded, poisson_sprinkle
from core.thickness import geodesic_thickness

router = APIRouter(tags=["thickness"])


@router.post("/geodesic-thickness", response_model=ThicknessResponse)
def thickness(request: ThicknessRequest) -> dict[str, object]:
    samples = []
    example = None
    for trial in range(request.trials):
        trial_seed = (request.seed + trial) % (2**32)
        try:
            random_points = poisson_sprinkle(
                request.expected_points,
                request.duration,
                trial_seed,
                max_points=180,
            )
        except SprinklingLimitExceeded as error:
            raise HTTPException(status_code=413, detail=str(error)) from error
        measurement = geodesic_thickness(
            random_points,
            request.duration,
            request.statistic,
        )
        if example is None:
            example = measurement
        samples.append(measurement)

    defined_values = [
        float(sample["thickness"])
        for sample in samples
        if sample["thickness"] is not None
    ]
    assert example is not None
    return {
        **example,
        "trial_samples": [
            {
                "thickness": sample["thickness"],
                "undefined_reason": sample["undefined_reason"],
                "longest_chain_length": sample["longest_chain_length"],
                "lmc_element_count": sample["lmc_element_count"],
                "measurement_element_count": sample["measurement_element_count"],
            }
            for sample in samples
        ],
        "ensemble": summarize(defined_values),
        "undefined_trials": request.trials - len(defined_values),
        "metadata": {
            "spacetime_dimension": 2,
            "duration": request.duration,
            "expected_points_per_trial": request.expected_points,
            "trials_requested": request.trials,
            "starting_seed": request.seed,
            "seed_increment": 1,
            "statistic": request.statistic,
            "definition": (
                "Mean |x| over the union of all longest maximal-chain elements, excluding "
                "source and target; ensemble mean over independent Poisson sprinklings."
            ),
            "source": "Ibrahim & Bombelli (2026), Section 3.1, arXiv:2611.09056v1.",
            "warning": "A bounded exploratory 1+1D computation; it is not a reproduction of the paper's 2D–4D numerical study.",
        },
    }
