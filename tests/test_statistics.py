import math

from core.statistics import summarize


def test_small_sample_confidence_interval_uses_student_t_critical_value() -> None:
    summary = summarize([1.0, 3.0])

    standard_error = 1.0
    interval = summary["confidence_95"]
    reported_error = summary["standard_error"]
    assert interval is not None and reported_error is not None
    assert math.isclose(reported_error, standard_error)
    assert math.isclose(
        interval[0],
        2.0 - 12.706 * standard_error,
    )
    assert math.isclose(
        interval[1],
        2.0 + 12.706 * standard_error,
    )


def test_thirty_sample_confidence_interval_uses_normal_approximation() -> None:
    summary = summarize([float(value) for value in range(30)])
    interval = summary["confidence_95"]
    mean = summary["mean"]
    standard_error = summary["standard_error"]
    assert interval is not None and mean is not None and standard_error is not None

    assert summary["confidence_method"] == "Student t interval for n < 30; normal approximation for n >= 30."
    assert math.isclose(
        interval[0],
        mean - 1.96 * standard_error,
    )
    assert math.isclose(
        interval[1],
        mean + 1.96 * standard_error,
    )
