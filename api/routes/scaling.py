import numpy as np
from fastapi import APIRouter, HTTPException

from api.schemas.requests import ScalingRequest
from api.schemas.responses import ScalingResponse
from core.dimension_estimation import estimate_dimension
from core.spacetime import interval_volume
from core.sprinkling import SprinklingLimitExceeded, poisson_sprinkle
from core.statistics import summarize
from core.thickness import geodesic_thickness

router = APIRouter(tags=["scaling analysis"])


def _power_law_fit(
    counts: list[float],
    thicknesses: list[float],
) -> tuple[float, float, float, float] | None:
    if (
        len(counts) < 3
        or len(set(counts)) < 3
        or len(counts) != len(thicknesses)
        or any(value <= 0 for value in counts + thicknesses)
    ):
        return None
    log_counts = np.log(np.asarray(counts))
    log_thickness = np.log(np.asarray(thicknesses))
    slope, intercept = np.polyfit(log_counts, log_thickness, 1)
    predicted = slope * log_counts + intercept
    residual_sum = float(np.sum((log_thickness - predicted) ** 2))
    total_sum = float(np.sum((log_thickness - np.mean(log_thickness)) ** 2))
    r_squared = 1.0 if total_sum == 0 else 1.0 - residual_sum / total_sum
    return float(slope), float(-slope), float(intercept), float(r_squared)


def _fit_group_means(
    trials: list[tuple[float, float | None]],
    duration: float,
) -> tuple[float, float] | None:
    defined_trials = [(count, thickness) for count, thickness in trials if thickness is not None]
    if not defined_trials:
        return None
    counts, thicknesses = zip(*defined_trials)
    return (
        float(np.mean(counts)),
        float(np.mean(thicknesses)) / duration,
    )


@router.post("/scaling-analysis", response_model=ScalingResponse)
def scaling_analysis(request: ScalingRequest) -> dict[str, object]:
    grouped_trials: list[list[tuple[float, float | None]]] = []
    output_points = []

    for size_index, expected_count in enumerate(request.expected_points):
        actual_counts: list[float] = []
        thickness_values: list[float] = []
        dimension_values: list[float] = []
        size_trials: list[tuple[float, float | None]] = []
        undefined_thickness = 0
        undefined_dimension = 0

        for trial in range(request.trials):
            seed = (request.seed + size_index * request.trials + trial) % (2**32)
            try:
                points = poisson_sprinkle(
                    expected_count,
                    request.duration,
                    seed,
                    max_points=150,
                )
            except SprinklingLimitExceeded as error:
                raise HTTPException(status_code=413, detail=str(error)) from error

            actual_counts.append(float(len(points)))
            thickness = geodesic_thickness(points, request.duration, "all")["thickness"]
            if thickness is None:
                undefined_thickness += 1
            else:
                thickness_values.append(float(thickness))
            size_trials.append(
                (float(len(points)), None if thickness is None else float(thickness))
            )

            dimension = estimate_dimension(points)
            if dimension["defined"]:
                dimension_values.append(float(dimension["value"]))
            else:
                undefined_dimension += 1

        grouped_trials.append(size_trials)
        output_points.append(
            {
                "expected_points": expected_count,
                "actual_points_summary": summarize(actual_counts),
                "thickness_summary": summarize(thickness_values),
                "dimension_summary": summarize(dimension_values),
                "undefined_thickness_trials": undefined_thickness,
                "undefined_dimension_trials": undefined_dimension,
            }
        )

    fit_groups = []
    for trials in grouped_trials:
        group_means = _fit_group_means(trials, request.duration)
        if group_means is not None and group_means[1] > 0:
            fit_groups.append(group_means)
    fit_counts = [count for count, _ in fit_groups]
    fit_thicknesses = [thickness for _, thickness in fit_groups]
    fit = _power_law_fit(fit_counts, fit_thicknesses)
    beta_interval = None
    valid_bootstrap_replicates = 0

    if fit is not None:
        bootstrap_rng = np.random.default_rng((request.seed ^ 0xC0FFEE) % (2**32))
        bootstrap_betas = []
        for _ in range(2000):
            bootstrap_counts = []
            bootstrap_thicknesses = []
            for trials in grouped_trials:
                if not trials:
                    continue
                sampled_indices = bootstrap_rng.integers(0, len(trials), size=len(trials))
                sampled_trials = [trials[int(index)] for index in sampled_indices]
                group_means = _fit_group_means(sampled_trials, request.duration)
                if group_means is not None and group_means[1] > 0:
                    bootstrap_counts.append(group_means[0])
                    bootstrap_thicknesses.append(group_means[1])
            bootstrap_fit = _power_law_fit(bootstrap_counts, bootstrap_thicknesses)
            if bootstrap_fit is not None:
                bootstrap_betas.append(bootstrap_fit[1])
        if bootstrap_betas:
            valid_bootstrap_replicates = len(bootstrap_betas)
            beta_interval = [
                float(np.quantile(bootstrap_betas, 0.025)),
                float(np.quantile(bootstrap_betas, 0.975)),
            ]

    return {
        "points": output_points,
        "fit": {
            "slope": fit[0] if fit else None,
            "beta": fit[1] if fit else None,
            "intercept": fit[2] if fit else None,
            "r_squared": fit[3] if fit else None,
            "beta_confidence_95": beta_interval,
            "reason": None if fit else "At least three distinct mean realized event counts with positive ensemble-mean thickness are required for a log-log fit.",
        },
        "metadata": {
            "spacetime_dimension": 2,
            "duration": request.duration,
            "spacetime_volume": interval_volume(request.duration),
            "expected_points": request.expected_points,
            "trials_per_size": request.trials,
            "starting_seed": request.seed,
            "seed_sequence": "seed + (size_index * trials_per_size) + trial, modulo 2^32",
            "fit": "OLS fit of log (ensemble-mean thickness / duration) against log mean realized Poisson event count among trials with defined thickness.",
            "beta_definition": "beta is minus the fitted log-log slope in <delta>/H proportional to N^-beta.",
            "bootstrap_replicates": 2000 if fit else 0,
            "bootstrap_valid_replicates": valid_bootstrap_replicates,
            "warning": "Exploratory low-cardinality 1+1D scaling; not a reproduction of the paper's 2D–4D results.",
        },
    }
