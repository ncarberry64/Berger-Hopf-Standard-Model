"""Continue the six BHSM parents at trip 1158 and test the joint spatial response."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

import numpy as np

from bhsm.systems import (pattern_action, pattern_bound, pattern_closure, pattern_flow,
                          pattern_history as ph, pattern_inverse, pattern_long, pattern_memory,
                          pattern_motion)
from bhsm.systems.gap_metric import require

CHECKPOINT = "b73031a46b98087062c14925985935cc840a8969"
BASE = Path("artifacts/systems")
OUTPUT = BASE/"parent_patterns.json"
HISTORY = BASE/"parent_patterns_history.json"
INPUTS = {
    "moving_response_history": "62fe2a687dd088d711cec0bc38cd7bd22445cc2d2ade4d082d4b5b6d71bcda05",
    "moving_response": "ff9e38eafbb5ced6c7182f5a97c64bbdc622092c09edc432f93038a139b0ea03",
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
}
SIGNS = ("ray_plus", "ray_minus", "total_plus", "total_minus")
UNFORCED = tuple(k for k, _, _, axis, _ in ph.experiments() if axis is None)


def load(key, root=ROOT):
    blob = (root/BASE/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(blob).hexdigest() == INPUTS[key], "changed input "+key)
    return json.loads(blob)


def clean(x):
    if isinstance(x, np.ndarray):
        return clean(x.tolist())
    if isinstance(x, np.generic):
        return clean(x.item())
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return list(map(clean, x))
    return float(f"{x:.13g}") if isinstance(x, float) else x


def advance(electron, start):
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = {k: pool.submit(ph.run, electron, start[case][key], axis, angle)
                for k, case, key, axis, angle in ph.experiments()}
        raw = {k: job.result() for k, job in jobs.items()}
        jobs = {k: pool.submit(ph.long_run, electron, start, k, raw.get(k)) for k in tuple(raw)+SIGNS}
        long = {k: job.result() for k, job in jobs.items()}
    return raw, long


def finite(r, long):
    trial = long["trials_e"]
    b = pattern_motion.sample(r, trial)
    before, err = pattern_flow.sample(r, trial, b)
    results = {}
    for k in SIGNS:
        a = pattern_motion.sample(r, long[k])
        after, error = pattern_flow.sample(r, long[k], a)
        rates = pattern_flow.audit(b, a, before, after)
        require(max([*err.values(), *error.values()]) < 1.e-8 and
                all(row["discrepancy"] < .001 and row["quadrature_change"] < .001
                    and row["relative_slope_error"] < 1.e-5 for row in rates["readings"].values()),
                "resolution of five simultaneous rates")
        weak = [pattern_inverse.weak(r, b, a, n, high) for n in (8, 12) for high in (8, 16, 32, 64)]
        results[k] = dict(rms=pattern_long.response_rms(b, a), pressure=pattern_inverse.pressure_change(r, a, b),
                          rates=rates, slope_errors=error, weak=weak,
                          memory=pattern_long.memory(r.layer, b, a, [trial["end"], long[k]["end"]]))
    return dict(inverse=pattern_inverse.inverse(r, b), slope_errors=err, cases=results)


def encode(raw=None, long=None):
    incoming, electron, previous = (load(k) for k in ("moving_response_history", "electron", "moving_response"))
    require(incoming["turns"] == ph.START and incoming["original_case"] == "e", "unforced histories")
    if raw is None:
        raw, long = advance(electron, incoming)
    r = ph.model(electron, incoming["trials"]["e"]["model"]["mu"])
    runs = [*raw.values(), *long.values()]
    checks = {k: max(v["checks"][k] for v in runs) for k in runs[0]["checks"]}
    checks["joined_energy"] = max(np.max(abs(v["live"]-v["live"][0]+v["mixing"])) for v in runs)
    require(max(checks.values()) < 1.e-8 and all(v["end"]["turns"] == ph.START+ph.LONG
            for v in long.values()), "complete continuation")
    for key in UNFORCED:
        case, family = key.split("_")
        require(np.array_equal(long[key]["states"][0], incoming[case][family]["state"]), "no reset")
    early, late = pattern_bound.audit(r, incoming, long, previous)
    results = dict(action=pattern_action.audit(electron, incoming),
                   closure=pattern_closure.audit(electron, incoming),
                   memory=pattern_memory.audit(electron, incoming),
                   early=early, late=late,
                   ledger=pattern_long.ledger(long), finite=finite(r, long), checks=checks)
    flags = dict(checkpoint=CHECKPOINT, inputs_sha256_lf=INPUTS, initial_turn=ph.START,
                 turns=ph.START+ph.LONG, original_case="e", physical_prediction=False,
                 physical_masses_derived=False, physical_anomalies=None, encapsulation_proved=False,
                 physical_occupation_selected=False, FULL_BHSM_COMPLETE=False, formal_promotion=False)
    def ends(prefix):
        return {key: long[prefix+"_"+key]["end"] for key in ph.FAMILIES}
    history = dict(**flags, trials=ends("trials"), empty=ends("empty"),
                   comparisons={k: long[k]["end"] for k in SIGNS},
                   preparation="Only trials.e continues the original release. All six occupied and empty "
                   "histories continue independently. Comparisons rotate strain rates at 1158 only.")
    report = dict(**flags, status="conditional generation and finite partial return of spatial patterns",
                  history=HISTORY.as_posix(), results=results, cells=ph.CELLS, early_trips=ph.TRIPS,
                  steps=[ph.STEP, 2*ph.STEP], finite_angle=ph.ANGLE, tolerance=1.e-10,
                  assumptions=["same retained optical action, no new source or change of coupling",
                               "initial rotation at constant material speed, both signs",
                               "comparison against ongoing motion, no time shift or late correction",
                               "optical contrast and pressure readings, no measured particle inputs"],
                  empirical_reference=None, relative_error=None)
    def dump(x, indent):
        return (json.dumps(x, sort_keys=True, indent=indent, allow_nan=False)+"\n").encode()
    return {OUTPUT: dump(clean(report), 2), HISTORY: dump(history, 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat parent response and history")
        for path, data in outputs.items():
            (ROOT/path).write_bytes(data)
    for path, data in outputs.items():
        require(data == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
