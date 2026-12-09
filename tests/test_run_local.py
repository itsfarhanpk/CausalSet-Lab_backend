import json
import sys

import pytest

from experiments.run_local import main


def test_local_runner_writes_a_versioned_backend_artifact(tmp_path, monkeypatch) -> None:
    output = tmp_path / "result.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_local",
            "--expected-points",
            "30",
            "--seed",
            "10",
            "--output",
            str(output),
        ],
    )

    main()

    artifact = json.loads(output.read_text(encoding="utf-8"))
    assert artifact["schema_version"] == 1
    assert artifact["generated_by"] == "causalset-lab-backend"
    assert artifact["metadata"]["expected_points"] == 30
    assert artifact["metadata"]["n_points"] == len(artifact["points"])


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["--expected-points", "-1"], "--expected-points must be between 2 and 300."),
        (["--duration", "nan"], "--duration must be greater than 0 and no more than 10."),
        (["--seed", "4294967296"], "--seed must be between 0 and 4294967295."),
    ],
)
def test_local_runner_reports_invalid_inputs(arguments, message, monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["run_local", *arguments])

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 2
    assert message in capsys.readouterr().err
