"""Test the local identity of the five charged histories from trip 1430."""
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

from bhsm.systems import (identity_angular, identity_exterior, identity_flux,
                          identity_pressure, sustain_history as sh)
from bhsm.systems.gap_metric import require
from bhsm.systems.preparation_history import errors
from bhsm.systems.recurrence_live import refine


BASE = "344b90e9c074569481a3ee1f7ac0c6843cc55ee6"
INPUTS = {key: sh.INPUTS[key] for key in ("parent_patterns_history", "electron")}
INPUTS["sustained_motion_history"] = "910d54e8475c09c139d24c6bcfaa0fc0fd771824573ef701b7ced6c8824b32b1"
OUTPUT = sh.FOLDER/"particle_identity.json"
HISTORY = sh.FOLDER/"particle_identity_history.json"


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


def inputs():
    raw = {}
    for key, want in INPUTS.items():
        data = (ROOT/sh.FOLDER/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(data).hexdigest() == want, "changed input "+key)
        raw[key] = json.loads(data)
    return raw["electron"], {1174: raw["parent_patterns_history"], 1430: raw["sustained_motion_history"]}


def cuts(archive):
    return {"e": archive["trials"]["e"], **archive["comparisons"]}


def step(electron, start, fine):
    require(start["turns"] == 1430 and start["model"]["cells"] == 384, "saved turn")
    if fine:
        start = refine(start)
    cells = start["model"]["cells"]
    response = sh.model(electron, start["model"]["mu"])
    l = response.layer
    end, states = {}, []
    h = sh.history(l, cycles=1, cells=cells, tol=1.e-11 if fine else 1.e-10,
                   free_launch=sh.matched(l), resume=start, save=end, record_state=states.append)
    require(len(states) == cells+1 and np.array_equal(states[0], start["state"])
            and np.array_equal(states[-1], end["state"]) and end["turns"] == 1431, "joined state")
    result, trace = identity_flux.trip(response, np.array(states))
    result["errors"] = errors(l, h)
    result["cells"] = cells
    return result, trace, end


def compare(x, y):
    return {k: compare(v, y[k]) if isinstance(v, dict)
            else np.max(abs(v-y[k][::2])) for k, v in x.items()}


def encode():
    electron, archives = inputs()
    start = cuts(archives[1430])
    response = sh.model(electron, start["e"]["model"]["mu"])
    require(set(start) == {"e", *sh.ARMS}, "all five original histories")
    centers = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = {k: pool.submit(step, electron, case, False) for k, case in start.items()}
        check = pool.submit(step, electron, start["e"], True)
        for turn, a in archives.items():
            c = cuts(a)
            states = np.array([z["state"] for z in c.values()])
            rows = identity_flux.central(identity_flux.observe(response, states))
            centers[str(turn)] = {key: {k: v[i] for k, v in rows.items()} for i, key in enumerate(c)}
        tests = {name: module.audit(electron, archives) for name, module in (
            ("pressure", identity_pressure), ("angular", identity_angular), ("exterior", identity_exterior))}
        native = {k: job.result() for k, job in jobs.items()}
        fine, trace, end = check.result()
    outputs = {key: row[0] for key, row in native.items()}
    central = native["e"]
    flags = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, initial_turn=1430, turns=1431,
                 original_case="e", physical_prediction=False, physical_masses_derived=False,
                 encapsulation_proved=False, stability_proved=False, physical_occupation_selected=False,
                 physical_boundary_selected=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)
    history = dict(**flags, trials={"e": central[2]}, comparisons={k: native[k][2] for k in sh.ARMS},
                   preparation="One trip from each saved electron history. Other families and empty "
                   "parents remain at 1174. Follow each native trace separately.")
    report = dict(**flags, **tests, endpoints=centers, cases=outputs, native_trace=central[1],
                  history=HISTORY.as_posix(), refinement=dict(case=fine,
                      max_coincident_difference=compare(central[1], trace),
                      max_end_state_difference=np.max(abs(np.subtract(end["state"], central[2]["state"])))),
                  status="conditional transport and inverse pressure requirements on optical tubes",
                  empirical_reference=None, relative_error=None, assumptions=[
                      "Same finite optical histories, no forcing, 384 cells at 1e-10 tolerance",
                      "Original arm also sampled at 768 cells and 1e-11 from the same incoming spline",
                      "Normalized occupations, reference clock and volume, no wall charge",
                      "Quarter and half inventories are diagnostic tests. No physical unit is set.",
                      "The 0.70 speed example at 119/384 was chosen after examining the original trip",
                      "Pressure requirements use a hypothetical unit-scale constant-tension skin",
                      "Sampled extrema and interpolated returns have no continuum error certificate"])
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
        require(outputs == encode(), "repeat identity audit")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
