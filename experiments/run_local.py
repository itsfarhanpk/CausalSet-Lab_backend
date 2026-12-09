"""Generate a small reproducible local result artifact for the frontend importer."""

import argparse
import json
from pathlib import Path

from core.experiments import run_trial
from core.sprinkling import SprinklingLimitExceeded


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-points", type=int, default=80)
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if not 2 <= args.expected_points <= 300:
        parser.error("--expected-points must be between 2 and 300.")
    if not 0 < args.duration <= 10:
        parser.error("--duration must be greater than 0 and no more than 10.")
    if not 0 <= args.seed <= 2**32 - 1:
        parser.error("--seed must be between 0 and 4294967295.")

    try:
        trial = run_trial(args.expected_points, args.duration, args.seed)
    except SprinklingLimitExceeded as error:
        parser.error(str(error))
    artifact = {
        "schema_version": 1,
        "generated_by": "causalset-lab-backend",
        "points": trial["points"],
        "relations": trial["relations"],
        "dimension_estimate": trial["dimension_estimate"],
        "metadata": {
            "dimension": "1+1D",
            "duration": args.duration,
            "seed": args.seed,
            "expected_points": args.expected_points,
            "n_points": trial["event_count"],
            "method": "Poisson sprinkling in a flat 1+1D Alexandrov interval.",
        },
    }
    output = json.dumps(artifact, indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()
