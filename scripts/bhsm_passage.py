"""Follow charged matter, field and work through both matches of a moving cap."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

from bhsm.systems import passage_analysis, passage_energy, passage_geometry, passage_wave
from bhsm.systems.gap_metric import require

WEAK = "artifacts/systems/weak.json"
TRANSITIONS = "artifacts/systems/transitions.json"
INPUTS = {
    WEAK: "594d5788a3564ef4e2c7eed888c8e9262f60363b889765bd9008b0f4522c0e67",
    TRANSITIONS: "4346e6bd343d73fdd910784113dad0315d933f766e591390efffbeb35d82c043",
}
OUTPUT = Path("artifacts/systems/passage.json")
SECTIONS = ("geometry", "energy", "cycle", "wave", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed passage input "+name)
    return json.loads(raw)


def integrate(data, transitions):
    """Compare clocks and endpoints. Keep the two independent energy units separate."""
    require(not any(d["physical_prediction"] for d in data.values())
            and not data["geometry"]["saved_history_reaches_either_match"]
            and not data["cycle"]["history_selected_by_action"], "review scope")
    bands = transitions["results"]["crossing"]["heavy_longitudinal_crossing_vR_open"]
    table = {}
    for key, run in data["cycle"]["runs"].items():
        h, unit = key.split("_")
        wave = data["wave"]["controls"][h][str(float(unit))]
        a = float(run["stations_A_and_hold"]["field"][0])
        b = float(run["stations_A_and_hold"]["e"][0])
        lo, hi = map(Q, bands[h])
        require(lo < a < hi < b and abs(wave["start_vR"]-a) < 1.e-6
                and abs(wave["turn_vR"]-b) < 1.e-6, "crossing order and shared endpoints")
        entry = {}
        for label in ("no_holds", "no_pause", "half_cycle_pause"):
            row = {k: float(v) for k, v in run[label].items()}
            require(abs(row["field_at_finish"]-row["net_field_exchange"]
                        -row["net_geometry_work_on_field"]) < 2.e-7
                    and abs(row["total_energy_change"]+row["work_to_geometry_outward"]
                            -row["work_from_geometry_inward"]) < 2.e-7,
                    "rounded final work")
            entry[label] = {k: run[label][k] for k in (
                "heavy_probability_at_finish", "field_at_finish", "total_energy_change")}
        table[key] = entry
    return {
        "shared_endpoints_for_wave_and_cycle": "first field match to first electron equality",
        "wave_energy_added_to_cycle": False,
        "runs": table, "cycle_energy_unit": "free launch energy",
        "physical_prediction": False,
    }


def audit(root=ROOT):
    weak, transitions = [load(root, name) for name in (WEAK, TRANSITIONS)]
    require(transitions["inputs_sha256_lf"] == {WEAK: INPUTS[WEAK]}
            and not transitions["formal_promotion"] and not weak["formal_promotion"]
            and len(weak["requirements"]) == 18 and all(
                r["classification"] == "OPEN_INTERNAL_BLOCKER"
                for r in weak["requirements"].values()), "review prior release state")
    results = {
        "geometry": passage_geometry.audit(weak, transitions),
        "energy": passage_energy.audit(transitions),
        "wave": passage_wave.audit(weak),
        "cycle": passage_analysis.audit(weak, transitions),
    }
    results["joint"] = integrate(results, transitions)
    return {
        "checkpoint": "8df011bca23f5f458c2700b81a7ca62ae6c6b05a",
        "inputs_sha256_lf": INPUTS,
        "scope": "conditional round longitudinal response and prescribed passage",
        "results": results, "physical_prediction": False, "formal_promotion": False,
        "empirical_reference": None, "relative_error": None,
        "open": ["parent normalization, formation state and self-consistent work history",
                 "unprojected charged propagation with current and junction response",
                 "other channels, physical rates and release requirements"],
        "FULL_BHSM_COMPLETE": False,
    }


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    ap.add_argument("--section", choices=SECTIONS)
    args = ap.parse_args()
    data = audit()
    if args.check or args.write:
        raw = encode(data)
        require(raw == encode(audit()), "passage results changed between runs")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "passage record")
        print("Verified", OUTPUT.as_posix())
    if args.section:
        print(encode(data["results"][args.section]).decode())
    elif not (args.check or args.write):
        print("Conditional results:", ", ".join(SECTIONS))
        print("No physical lifetime or release promotion.")


if __name__ == "__main__":
    main()
