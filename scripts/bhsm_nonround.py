"""Local shape, signed charged response and the extent of a forward clock."""
import argparse
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

import numpy as np
from bhsm.systems import (nonround_history, nonround_field, nonround_return,
                          nonround_analysis)
from bhsm.systems.gap_metric import require

WEAK = "artifacts/systems/weak.json"
PASSAGE = "artifacts/systems/passage.json"
MOTION = "artifacts/systems/motion.json"
N12 = "artifacts/n12_direct_checkpoint/BHSM_N12_"
CERT = N12+"COMPLETE_PERSISTENT_CHILD_CERTIFICATE.json"
WITNESS = N12+"POSITIVE_DURATION_PERSISTENCE_WITNESS.json"
STATE = N12+"COMPLETE_PERSISTENT_CHILD_STATE.npz"
INPUTS = {
    WEAK: "594d5788a3564ef4e2c7eed888c8e9262f60363b889765bd9008b0f4522c0e67",
    PASSAGE: "a3d8a9950e948a13208f8e79a0ef0ae7ee7e677031c3f5d372f46a912264a431",
    MOTION: "2300c7508186e2e2ebad01c1653f4355d038ed861a865783d7d98b2f00973d55",
    CERT: "f5dc5d969410fbcd32dd8466bb2fb2a1bf78b67d5bc39215778d618df5cf155b",
    WITNESS: "bb2c471c0ce71a9c4ddb0f936f02362d0e5e5da6a5ae474075f043656458dd8f",
    STATE: "8aee33c46c320a36384c83e6b9bde387ae3e565d99c7d49c606895229b796890",
}
OUTPUT = Path("artifacts/systems/nonround.json")
SECTIONS = ("history", "field", "return", "flow", "joint")


def load(root, name):
    raw = (root/name).read_bytes()
    if name != STATE:
        raw = raw.replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed nonround input "+name)
    if name == STATE:
        with np.load(io.BytesIO(raw), allow_pickle=False) as data:
            return data["state"]
    return json.loads(raw)


def integrate(data, motion):
    require(not any(v["physical_prediction"] for v in data.values())
            and not data["flow"]["verified_continuum_history"], "review scope")
    runs = data["flow"]["runs"]
    table = {}
    for name, row in runs.items():
        family, preparation = name.split("_")
        start, finish = row["start"], row["finish"]
        prev = motion["results"]["joint"]["runs"][family]
        if preparation == "delayed":
            require(abs(start["heavy"]-prev["heavy_probability_on_inward_arrival"]) < 1.e-9,
                    "imported delayed preparation")
        require(abs(start["heavy"]-finish["heavy"]) < 1.e-5
                and row["constraint_and_fold"]["clock_curvature"] < 0, "review trial")
        table[name] = {
            "initial_heavy": start["heavy"], "final_heavy": finish["heavy"],
            "change_in_heavy": finish["heavy"]-start["heavy"],
            "proper_duration": finish["proper_time"],
            "radius_ratio": finish["boundary"]["R4"]/start["boundary"]["R4"],
            "earlier_held_target_if_delayed":
                prev["prior_held_final_heavy_probability"] if preparation == "delayed" else None,
        }
    return {"runs": table, "positive_time_return_observed": False,
            "delayed_tau_proper_durations_by_shape_order": {
                "12": table["tau_delayed"]["proper_duration"],
                **{str(v["order"]): v["proper_time"] for v in data["flow"]["higher_shape_tests"]}},
            "empty_launch_measures_persistence": True,
            "loaded_launch_tests_recovery": True, "physical_prediction": False}


def audit(root=ROOT):
    weak, passage, motion, cert, witness, state = [load(root, k) for k in INPUTS]
    require(motion["inputs_sha256_lf"][WEAK] == INPUTS[WEAK]
            and motion["inputs_sha256_lf"][PASSAGE] == INPUTS[PASSAGE]
            and not motion["formal_promotion"] and len(weak["requirements"]) == 18
            and all(v["classification"] == "OPEN_INTERNAL_BLOCKER"
                    for v in weak["requirements"].values()), "review preceding results")
    data = {
        "history": nonround_history.audit(cert, witness, state),
        "field": nonround_field.audit(weak),
        "return": nonround_return.audit(passage, witness, cert, state, motion),
        "flow": nonround_analysis.audit(weak, passage, witness, state),
    }
    data["joint"] = integrate(data, motion)
    return {
        "checkpoint": "df8e102f89164c516393171cbd036ce36c685cb8",
        "inputs_sha256_lf_except_binary": INPUTS,
        "scope": "numerical nonround preparations seeded by the earlier child endpoint",
        "results": data, "physical_prediction": False, "formal_promotion": False,
        "empirical_reference": None, "relative_error": None,
        "open": ["spatial convergence of joint child data and local balance",
                 "future continuation or physical event across the clock limit",
                 "two-sided charged junction, full spin channels and physical formation"],
        "FULL_BHSM_COMPLETE": False,
    }


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False, default=lambda x: x.tolist())+"\n").encode()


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
        require(raw == encode(audit()), "nonround results changed between runs")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "nonround record")
        print("Verified", OUTPUT.as_posix())
    if args.section:
        print(encode(data["results"][args.section]).decode())
    elif not (args.check or args.write):
        print("Conditional results:", ", ".join(SECTIONS))
        print("No physical lifetime inferred or change in release status.")


if __name__ == "__main__":
    main()
