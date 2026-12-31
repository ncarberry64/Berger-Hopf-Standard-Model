"""Reproduce the BHSM moving charged and magnetic response from the trip 1156 cut."""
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

from bhsm.systems import (response_flight as flight, response_inverse, response_occupation,
                          response_poles, response_projection, response_recovery, response_screen)
from bhsm.systems.gap_metric import require
from bhsm.systems.lepton_optical import scales

CHECKPOINT = "62c12cbe1bb241dbbd3671cb7eed86b50410e5da"
FAMILIES = ("e", "mu", "tau")
BASE = Path("artifacts/systems")
OUTPUT = BASE/"moving_response.json"
HISTORY = BASE/"moving_response_history.json"
OP = "operation_muon_family_pauli_20261215"
INPUTS = {
    "charged_channels_history": "fdb3ed2711a42b9108b6193e6c557a207d232cc0071c59bcf1b284849845812f",
    "charged_channels": "172eed72cc844fbabd750c8feedf654eecd715e2fa7054cb18cb3a68f119ad57",
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    OP: "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d",
}


def load(key, root=ROOT):
    blob = (root/BASE/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(blob).hexdigest() == INPUTS[key], "changed input "+key)
    return json.loads(blob)


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return list(map(clean, x))
    return float(f"{x:.13g}") if isinstance(x, float) else x


def advance(electron, start):
    result, occupied, empty, states = flight.run(electron, start)
    recovery = response_recovery.recovery(result["launches"])
    recovery["direct"] = response_recovery.composed(electron, start, recovery)
    result["recovery"] = recovery
    return result, occupied, empty, dict(model=start["model"], anchors=states)


def audit():
    incoming = load("charged_channels_history")
    trials, op, electron = incoming["trials"], load(OP), load("electron")
    xs = scales(electron, op)
    require(incoming["turns"] == 1156 and incoming["original_case"] == "e"
            and all(trials[k]["model"]["mu"] == xs[k] for k in FAMILIES), "saved original weights")
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs = {k: pool.submit(advance, electron, trials[k]) for k in FAMILIES}
        records, occupied, empty, cuts = [dict(zip(FAMILIES, rows, strict=True))
                                          for rows in zip(*(job.result() for job in jobs.values()), strict=True)]
    family = op["family"]
    projection = response_projection.audit(electron, family, trials)
    occupation = response_occupation.audit(electron, family, trials)
    inverse = response_inverse.audit(electron, family, cuts, records)
    common = response_recovery.common(family, records)
    screen = response_screen.audit(trials, records, op)
    poles = response_poles.audit(op, load("charged_channels")["results"])
    for k in FAMILIES:
        first = records[k]["launches"][0]["uniform"]
        require(abs(first["initial_slope"][0]-occupation["cases"][k]["scalar_impulse_slope"]) < 1.e-8,
                "pressure and current reconstruct scalar slope")
        require(occupied[k]["turns"] == empty[k]["turns"] == 1158, "same two new returns")
    flags = dict(checkpoint=CHECKPOINT, inputs_sha256_lf=INPUTS, physical_prediction=False,
                 physical_masses_derived=False, physical_anomalies=None, encapsulation_proved=False,
                 physical_occupation_selected=False, FULL_BHSM_COMPLETE=False, formal_promotion=False)
    history = dict(**flags, initial_turn=1156, turns=1158, original_case="e", trials=occupied,
                   empty=empty, preparation="Unforced continuations only. Empty branches matched at "
                   "1156 and evolved independently. Only trials.e continues the original release.")
    results = dict(projection=projection, occupation=occupation, inverse=inverse, screen=screen,
                   poles=poles, common=common, flights=records)
    report = dict(**flags, status="conditional finite moving response and joint readout constraints",
                  history=HISTORY.as_posix(), results=results, launch_turns=[1156, 1157],
                  inputs=list(flight.INPUTS), outputs=list(flight.KEYS), steps=[2*flight.STEP, flight.STEP],
                  cells=flight.CELLS, trace_intervals_per_return=48, optical_period=flight.T,
                  assumptions=["real optical exchange probes in the retained spatial sector",
                               "one pair per preparation with its moving fields and returning sky",
                               "magnetic input couples to bare Hopf current with charge factored out",
                               "residuals test late impulses only, no imposed recovery in the saved state"],
                  empirical_reference="Operation Muon comparisons in screen and poles only", relative_error=None)
    return clean(report), history


def encode():
    report, history = audit()
    def dump(x, indent):
        return (json.dumps(x, sort_keys=True, indent=indent, allow_nan=False)+"\n").encode()
    return {OUTPUT: dump(report, 2), HISTORY: dump(history, 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat moving response and history")
        for path, data in outputs.items():
            (ROOT/path).write_bytes(data)
    for path, data in outputs.items():
        require(data == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
