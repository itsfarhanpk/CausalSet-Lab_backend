import math
from collections.abc import Sequence

_T_975 = {
    1: 12.706,
    2: 4.303,
    3: 3.182,
    4: 2.776,
    5: 2.571,
    6: 2.447,
    7: 2.365,
    8: 2.306,
    9: 2.262,
    10: 2.228,
    11: 2.201,
    12: 2.179,
    13: 2.160,
    14: 2.145,
    15: 2.131,
    16: 2.120,
    17: 2.110,
    18: 2.101,
    19: 2.093,
    20: 2.086,
    21: 2.080,
    22: 2.074,
    23: 2.069,
    24: 2.064,
    25: 2.060,
    26: 2.056,
    27: 2.052,
    28: 2.048,
    29: 2.045,
}


def summarize(values: Sequence[float]) -> dict[str, float | int | None]:
    count = len(values)
    mean = sum(values) / count if count else None
    if count < 2:
        standard_deviation = None
        standard_error = None
        confidence_interval = None
    else:
        assert mean is not None
        standard_deviation = math.sqrt(sum((value - mean) ** 2 for value in values) / (count - 1))
        standard_error = standard_deviation / math.sqrt(count)
        critical_value = 1.96 if count >= 30 else _T_975[count - 1]
        confidence_interval = [
            mean - critical_value * standard_error,
            mean + critical_value * standard_error,
        ]
    return {
        "count": count,
        "mean": mean,
        "sample_standard_deviation": standard_deviation,
        "standard_error": standard_error,
        "confidence_95": confidence_interval,
        "confidence_method": "Student t interval for n < 30; normal approximation for n >= 30.",
    }
