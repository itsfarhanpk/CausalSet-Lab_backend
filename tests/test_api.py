import math

from fastapi.testclient import TestClient

from api.routes.scaling import _fit_group_means, _power_law_fit
from main import _allowed_origins, app

client = TestClient(app)


def test_health_and_info() -> None:
    assert client.get("/api/health").json() == {"status": "ok"}
    info = client.get("/api/v1/info").json()
    assert info["supported_spacetime"] == "1+1D Minkowski"


def test_simulation_and_seed_reproducibility() -> None:
    payload = {"expected_points": 12, "seed": 9}
    first = client.post("/api/v1/simulation", json=payload)
    second = client.post("/api/v1/simulation", json=payload)
    assert first.status_code == 200
    assert first.json() == second.json()
    assert first.json()["metadata"]["n_points"] == len(first.json()["points"])
    assert first.json()["metadata"]["expected_points"] == 12


def test_core_experiment_routes_return_real_results() -> None:
    payload = {"expected_points": 12, "seed": 9}
    graph = client.post("/api/v1/causal-graph", json=payload)
    dimension = client.post("/api/v1/dimension-estimation", json=payload)
    chains = client.post("/api/v1/longest-chains", json=payload)
    monte_carlo = client.post(
        "/api/v1/monte-carlo",
        json={"expected_points": 12, "trials": 2, "seed": 9},
    )
    assert graph.status_code == dimension.status_code == chains.status_code == monte_carlo.status_code == 200
    assert graph.json()["metadata"]["n_points"] == len(graph.json()["points"])
    assert graph.json()["metadata"]["hasse_edge_count"] == len(graph.json()["hasse_edges"])
    assert len(dimension.json()["points"]) == dimension.json()["metadata"]["n_points"]
    assert len(chains.json()["chain_edges"]) == chains.json()["chain"]["length"] - 1
    assert monte_carlo.json()["metadata"]["trials_requested"] == 2
    assert len(monte_carlo.json()["longest_chain_lengths"]) == 2


def test_monte_carlo_seed_sequence_wraps_at_numpy_limit() -> None:
    response = client.post(
        "/api/v1/monte-carlo",
        json={"expected_points": 8, "trials": 2, "seed": 4_294_967_295},
    )
    assert response.status_code == 200


def test_validation_rejects_excessive_or_unknown_input() -> None:
    assert client.post("/api/v1/sprinkling", json={"expected_points": 301}).status_code == 422
    assert client.post("/api/v1/sprinkling", json={"unknown": True}).status_code == 422
    assert client.post("/api/v1/sprinkling", json={"expected_points": "40"}).status_code == 422


def test_cors_preflight_for_configured_development_origin() -> None:
    response = client.options(
        "/api/v1/simulation",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_cors_preflight_allows_deployed_frontend_origin() -> None:
    response = client.options(
        "/api/v1/causal-graph",
        headers={
            "Origin": "https://causalsetlabfrontend.vercel.app",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://causalsetlabfrontend.vercel.app"


def test_configured_cors_origins_extend_the_builtin_allowlist(monkeypatch) -> None:
    monkeypatch.setenv("ALLOWED_ORIGINS", "https://preview.example,http://localhost:3000")
    assert _allowed_origins() == [
        "http://localhost:3000",
        "https://causalsetlabfrontend.vercel.app",
        "https://preview.example",
    ]


def test_thickness_api_returns_seeded_ensemble_and_sourced_definition() -> None:
    response = client.post(
        "/api/v1/geodesic-thickness",
        json={
            "expected_points": 40,
            "trials": 3,
            "seed": 12,
            "statistic": "all",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["metadata"]["spacetime_dimension"] == 2
    assert len(body["trial_samples"]) == 3
    assert body["metadata"]["source"].endswith("arXiv:2611.09056v1.")
    assert body["thickness"] is None or body["thickness"] >= 0
    assert body["ensemble"]["confidence_95"] is not None


def test_scaling_api_has_bounded_sizes_and_uncertainty() -> None:
    payload = {
        "expected_points": [10, 20, 40],
        "trials": 3,
        "seed": 4,
        "duration": 1.0,
    }
    response = client.post(
        "/api/v1/scaling-analysis",
        json=payload,
    )
    repeat = client.post("/api/v1/scaling-analysis", json=payload)
    assert response.status_code == 200
    assert response.json() == repeat.json()
    assert len(response.json()["points"]) == 3
    result = response.json()
    assert result["metadata"]["bootstrap_replicates"] == 2000
    valid_replicates = result["metadata"]["bootstrap_valid_replicates"]
    assert 0 <= valid_replicates <= result["metadata"]["bootstrap_replicates"]
    assert "thickness / duration" in result["metadata"]["fit"]
    if result["fit"]["beta"] is not None:
        assert valid_replicates > 0
        assert result["fit"]["beta_confidence_95"] is not None
    normalized = client.post(
        "/api/v1/scaling-analysis",
        json={**payload, "duration": 2.0},
    )
    assert normalized.status_code == 200
    normalized_fit = normalized.json()["fit"]
    fit = result["fit"]
    if fit["beta"] is not None:
        assert math.isclose(normalized_fit["beta"], fit["beta"], abs_tol=1e-12)
        assert math.isclose(normalized_fit["intercept"], fit["intercept"], abs_tol=1e-12)
        assert normalized_fit["beta_confidence_95"] == fit["beta_confidence_95"]
    assert client.post(
        "/api/v1/scaling-analysis",
        json={"expected_points": [20, 10, 40], "trials": 2},
    ).status_code == 422


def test_power_law_fit_recovers_known_beta_and_rejects_repeated_counts() -> None:
    fit = _power_law_fit(
        [100.0, 400.0, 1600.0],
        [0.2, 0.1, 0.05],
    )
    assert fit is not None
    assert math.isclose(fit[0], -0.5, abs_tol=1e-12)
    assert math.isclose(fit[1], 0.5, abs_tol=1e-12)
    assert math.isclose(fit[2], math.log(2.0), abs_tol=1e-12)
    assert math.isclose(fit[3], 1.0, abs_tol=1e-12)
    assert _power_law_fit([100.0, 100.0, 100.0], [0.2, 0.1, 0.05]) is None


def test_scaling_group_means_keep_count_and_thickness_samples_paired() -> None:
    means = _fit_group_means([(10.0, 0.2), (100.0, None)], duration=2.0)
    assert means == (10.0, 0.1)
    assert _fit_group_means([(10.0, None)], duration=2.0) is None
