"""Check the archived TFC comparisons without requiring the separate JAX environment."""
import csv
import hashlib
import math
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1] / "research/tfc/2027-01-02"


def records(name):
    with (STUDY / "data" / f"{name}.csv").open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def test_tfc_manifest():
    manifest = (STUDY / "SHA256SUMS.txt").read_text(encoding="utf8").splitlines()
    assert len(manifest) == 41
    for entry in manifest:
        expected, name = entry.split("  ", 1)
        actual = hashlib.sha256((STUDY / name).read_bytes()).hexdigest()
        assert actual == expected, name


def test_tfc_equal_energy_launch_work_and_constraints():
    rows = records("pulse")
    assert len(rows) == 216
    grouped = {}
    for row in rows:
        pair = tuple(row[k] for k in ("n", "case", "E", "at"))
        grouped.setdefault(pair, set()).add(row["label"])
        work = float(row["A_em"]) + float(row["B_em"])
        scale = {"E": 7, "M": -5}[row["label"]]
        assert math.isclose(work, scale * float(row["E"]), abs_tol=1e-12)
        for key in ("constraint", "match", "power", "lin_res", "strong_weak"):
            assert abs(float(row[key])) < 1e-8
    assert len(grouped) == 108
    assert all(labels == {"E", "M"} for labels in grouped.values())


def test_tfc_does_not_promote_transient_matches_to_preservation():
    singles = records("zeros")
    assert len(singles) == 12
    for row in singles:
        assert abs(float(row["aw"])) < 1e-8
        assert abs(float(row["ad"])) > 0.09
        assert abs(float(row["j4"])) > 0.2

    mixed = records("mixed")
    assert {row["case"] for row in mixed} == {"original", "alternative"}
    for row in mixed:
        if row["case"] == "original":
            assert abs(float(row["aw"])) < 1e-8
            assert abs(float(row["jerk"])) < 1e-4
        else:
            assert abs(float(row["aw"])) > 1e-4

    plateau = [
        float(row["fourth"]) for row in records("fourth")
        if float(row["step"]) in (0.000128, 0.000064)
    ]
    assert len(plateau) == 8
    assert all(13394 < value < 13396 for value in plateau)


def test_tfc_archived_contrast_remains_unresolved():
    uniform = [
        row for row in records("joint_paired")
        if row["quantity"] == "F_geom" and row["mode"] == "uniform"
    ]
    assert len(uniform) == 1
    assert 0.99 < float(uniform[0]["change_over_retained"]) < 1.01
