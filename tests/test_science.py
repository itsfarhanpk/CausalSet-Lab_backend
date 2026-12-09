import math

import numpy as np

from core.causal_relations import hasse_matrix, relation_matrix
from core.dimension_estimation import estimate_dimension, expected_relation_fraction
from core.geodesics import analyze_longest_chains, longest_chain_union
from core.spacetime import add_interval_endpoints, interval_volume
from core.sprinkling import poisson_sprinkle


def test_poisson_sprinkling_is_reproducible_and_inside_interval() -> None:
    first = poisson_sprinkle(25, 2.0, 17)
    assert first == poisson_sprinkle(25, 2.0, 17)
    assert 0 <= len(first) <= 400
    assert all(0 <= point["t"] <= 2 for point in first)
    assert all(abs(point["x"]) <= min(point["t"], 2 - point["t"]) for point in first)
    assert [point["id"] for point in first] == list(range(len(first)))


def test_alexandrov_interval_volume_is_duration_squared_over_two() -> None:
    assert interval_volume(1.0) == 0.5
    assert interval_volume(2.0) == 2.0


def test_poisson_sprinkling_realizes_poisson_count_statistics() -> None:
    counts = [len(poisson_sprinkle(50, 1.0, seed)) for seed in range(400)]
    assert abs(float(np.mean(counts)) - 50) < 2
    assert abs(float(np.var(counts, ddof=1)) - 50) < 10


def test_sprinkling_is_uniform_in_null_coordinates() -> None:
    points = poisson_sprinkle(10_000, 2.0, 2026, max_points=11_000)
    u = np.asarray([point["t"] + point["x"] for point in points])
    v = np.asarray([point["t"] - point["x"] for point in points])

    assert 9_500 < len(points) < 10_500
    for coordinates in (u, v):
        assert abs(float(np.mean(coordinates)) - 1.0) < 0.03
        assert abs(float(np.var(coordinates)) - 1.0 / 3.0) < 0.02
        bins, _ = np.histogram(coordinates, bins=10, range=(0.0, 2.0))
        expected = len(points) / 10
        assert max(abs(float(value) - expected) for value in bins) < 6 * math.sqrt(expected)


def test_known_causal_order_and_hasse_reduction() -> None:
    points = [
        {"id": 0, "t": 0.0, "x": 0.0},
        {"id": 1, "t": 1.0, "x": 0.0},
        {"id": 2, "t": 2.0, "x": 0.0},
    ]
    relations = relation_matrix(points)
    np.testing.assert_array_equal(
        relations,
        [[False, True, True], [False, False, True], [False, False, False]],
    )
    np.testing.assert_array_equal(
        hasse_matrix(relations),
        [[False, True, False], [False, False, True], [False, False, False]],
    )
    assert analyze_longest_chains(points)["nodes"] == [0, 1, 2]


def test_hasse_reduction_preserves_exactly_the_transitive_closure() -> None:
    points = [
        {"id": 0, "t": 0.0, "x": 0.0},
        {"id": 1, "t": 0.3, "x": 0.0},
        {"id": 2, "t": 0.5, "x": -0.1},
        {"id": 3, "t": 0.5, "x": 0.1},
        {"id": 4, "t": 0.7, "x": 0.0},
        {"id": 5, "t": 1.0, "x": 0.0},
    ]
    relations = relation_matrix(points)
    reduced = hasse_matrix(relations)
    closure = reduced.copy()
    for intermediate in range(len(points)):
        closure |= closure[:, intermediate, None] & closure[intermediate, None, :]

    np.testing.assert_array_equal(closure, relations)
    for source, target in np.argwhere(reduced):
        assert not any(
            relations[source, middle] and relations[middle, target]
            for middle in range(len(points))
        )


def test_longest_chain_and_all_lmc_union_match_exhaustive_enumeration() -> None:
    random_points = [
        {"id": 0, "t": 0.3, "x": 0.0},
        {"id": 1, "t": 0.5, "x": -0.1},
        {"id": 2, "t": 0.5, "x": 0.1},
        {"id": 3, "t": 0.7, "x": 0.0},
    ]
    points = add_interval_endpoints(random_points, duration=1.0)
    reduced = hasse_matrix(relation_matrix(points))
    paths: list[list[int]] = []

    def visit(path: list[int]) -> None:
        current = path[-1]
        if current == len(points) - 1:
            paths.append(path)
            return
        for target in np.flatnonzero(reduced[current]):
            visit([*path, int(target)])

    visit([0])
    longest = [path for path in paths if len(path) == max(map(len, paths))]
    expected_nodes = {node for path in longest for node in path}
    expected_edges = {
        (source, target)
        for path in longest
        for source, target in zip(path, path[1:])
    }

    chain = analyze_longest_chains(points)
    union = longest_chain_union(points)
    assert chain["length"] == len(longest[0])
    assert len(chain["nodes"]) == chain["length"]
    assert union["length"] == len(longest[0])
    assert set(union["nodes"]) == expected_nodes
    assert {tuple(edge) for edge in union["edges"]} == expected_edges


def test_myrheim_meyer_reference_values_and_seeded_estimate() -> None:
    assert math.isclose(expected_relation_fraction(1), 1.0)
    assert math.isclose(expected_relation_fraction(2), 0.5)
    assert math.isclose(expected_relation_fraction(3), 8 / 35)
    assert math.isclose(expected_relation_fraction(4), 0.1)
    result = estimate_dimension(poisson_sprinkle(100, 1.0, 2026))
    assert result["defined"] is True
    assert 1 <= result["value"] <= 10


def test_lightlike_pair_is_not_counted_as_strict_timelike() -> None:
    points = [{"id": 0, "t": 0.0, "x": 0.0}, {"id": 1, "t": 1.0, "x": 1.0}]
    assert relation_matrix(points).sum() == 0


def test_seeded_relation_fraction_is_statistically_consistent_in_1_plus_1d() -> None:
    fractions = []
    for seed in range(40):
        points = poisson_sprinkle(64, 1.0, seed)
        if len(points) >= 2:
            pair_count = len(points) * (len(points) - 1) / 2
            fractions.append(relation_matrix(points).sum() / pair_count)
    assert abs(float(np.mean(fractions)) - 0.5) < 0.03


def test_all_longest_chain_elements_and_paper_thickness_definition() -> None:
    from core.thickness import geodesic_thickness

    sample = geodesic_thickness(
        [
            {"id": 0, "t": 0.5, "x": -0.1},
            {"id": 1, "t": 0.5, "x": 0.1},
        ],
        duration=1.0,
        statistic="all",
    )
    assert sample["longest_chain_length"] == 3
    assert sample["lmc_element_count"] == 2
    assert sample["measurement_element_count"] == 2
    assert math.isclose(sample["thickness"], 0.1)
    assert len(sample["lmc_edges"]) == 4


def test_middle_third_thickness_can_be_undefined_with_explanation() -> None:
    from core.thickness import geodesic_thickness

    sample = geodesic_thickness(
        [{"id": 0, "t": 0.2, "x": 0.0}],
        duration=1.0,
        statistic="middle_third",
    )
    assert sample["thickness"] is None
    assert sample["undefined_reason"]
