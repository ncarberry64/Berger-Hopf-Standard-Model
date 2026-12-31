"""Continue two optical returns and evaluate internal-mode response comparisons."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (encapsulation_exposure as exposure, encapsulation_flight as flight,
                          encapsulation_kinetic as kinetic, encapsulation_mass as mass,
                          encapsulation_stationary as stationary)
from bhsm.systems.gap_metric import require
from bhsm.systems.lepton_optical import scales
from bhsm.systems.parent_stationary_energy import model

CHECKPOINT = "b665cc823e2a5e19db63599ad3e4ae0f4abe77ef"
BASE = Path("artifacts/systems")
OUTPUT = BASE/"encapsulation_response.json"
HISTORY = BASE/"encapsulation_history.json"
HISTORICAL = "docs/BHSM_COMPLETION_GAP_CLOSURE_V2.json"
POLE = "artifacts/action_extension/BHSM_AE31_C2_FULL_SCALAR_DERIVATIVE_POLE.json"
INPUTS = {
    POLE: "87a3a8b0828cdb5fbf1f37dd0ad220dafc9577694377b109ff573fd8c24e8215",
    "baseline": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "operation_muon_family_pauli_20261215": "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d",
    "recurrence_history": "371ea747704c94134ceb4888a4b7babe24518e177df1ddb037712cee114cefbc",
    "level_exchange_history": "889a233c40bcf6e979174bb591e2fd5fe56c2d846a1c1fe78663b1f1db516baa",
    "motion_history": "248ef07a0f7c70b9ef692924f5cae749a78bb5c0b1f5965636af16b5dd29eb76",
    "equilibrium_history": "3d4c836461c6fb92b9d8b88d97727284fc898c490939457f6c4de439ad99e62e",
    "parent_energy": "d2cd3940dd339c3c06756759f2e7a06fbf2ec4ffa17d847d48508ccb2e71bd70",
    HISTORICAL: "0aef688863f132241175c2338b6277cce23606bbabc060e4f0f27e3d98d1012f",
}


def load(key, root=ROOT):
    path = Path(key) if key in (HISTORICAL, POLE) else BASE/(key+".json")
    raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[key], "changed source "+key)
    return json.loads(raw)


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return list(map(clean, x))
    return float(f"{x:.13g}") if isinstance(x, float) else x


def inputs():
    electron = load("electron")
    op = load("operation_muon_family_pauli_20261215")
    old = load(HISTORICAL)["lepton_eta"]["preferred_candidate"]
    require(old["candidate"] == "screened_8alpha_over_9pi" and old["candidate_only"]
            and not old["derived"], "historical diagnostic")
    eta = old["eta_l"]
    xs = scales(electron, op)
    ze, zm, _ = mass.costs(op["family"], eta)
    xs.update(old_e=xs["e"]*ze, old_mu=xs["mu"]*zm)
    return electron, op, eta, xs


def earlier(layer, start):
    recurrence = load("recurrence_history")
    snapshots = [recurrence[k]["restart"] for k in ("early", "late")]
    snapshots.extend(load(k+"_history")["restart"] for k in ("level_exchange", "motion"))
    return [flight.point(layer, r) for r in [*snapshots, start]]


def verify(steady, runs, coarse):
    maximum = max(max(r["resolution_change"].values()) for r in steady.values())
    require(maximum < 1.e-8, "stationary higher degree")
    keys = ["alignment", "mean_contrast", "pressure_rms_change", "strain_rms_change"]
    distance = {k: max(abs(row[k]-coarse[f]["flights"][i][k]) for f in runs
                       for i, row in enumerate(runs[f]["flights"])) for k in keys}
    require(distance["alignment"] < 2.e-5 and distance["mean_contrast"] < 1.e-5 and
            distance["pressure_rms_change"] < .0002, "two contact histories")
    for r in runs.values():
        for a in r["flights"]:
            require(a["mixing"] > 0 and a["transfer_error"] < 1.e-6, "live return checks")
    return dict(max_stationary_change=maximum, matched_vs_fine=distance,
                max_work_error=max(v["checks"]["work"] for v in runs.values()),
                max_transfer_quad_error=max(a["transfer_error"] for v in runs.values()
                                            for a in v["flights"]))


def audit():
    electron, op, eta, xs = inputs()
    modes = load("baseline")["results"]["family"]["modes"]
    paths = load("equilibrium_history")["cases"]
    start = paths["fine"]["restart"]
    snapshots = earlier(model(electron, xs["e"]).layer, start)
    steady = stationary.audit(electron, xs, load("parent_energy")["results"]["stationary"])
    coarse = flight.trials(electron, xs, paths["matched"]["restart"])[0]
    returns, ends = flight.trials(electron, xs, start, tol=1.e-10)
    checks = verify(steady, returns, coarse)
    saved = dict(checkpoint=CHECKPOINT, original_case="e", trials=ends,
                 initial_turn=1152, turns=1154, inputs_sha256_lf=INPUTS,
                 assumptions="Only e continues the original electron. All other labels start "
                             "new preparations at trip 1152 at recorded cost.",
                 physical_prediction=False, FULL_BHSM_COMPLETE=False)
    # Compare only after both response calculations.
    family, reference = op["family"], op["post_comparison"]
    results = dict(earlier=snapshots, stationary=steady, flights=returns, checks=checks,
                   operator_differences=mass.geometry(modes),
                   channels=mass.scalar_channels(family, steady, load(POLE), reference),
                   comparisons=mass.audit(family, reference, eta, steady, returns),
                   exposure=exposure.audit(family, reference, eta),
                   kinetic=kinetic.audit(family, reference, eta))
    return clean(dict(checkpoint=CHECKPOINT, inputs_sha256_lf=INPUTS, results=results,
                      status="conditional internal response and constraints on mass corrections",
                      assumptions=["Operation Muon geometry and common optical support",
                                   "fixed incoming history, two new flights and separate stationary rays",
                                   "historical 8/9 diagnostic only, no empirical tuning",
                                   "normalized mass matrix elements are not physical pole masses"],
                      history=HISTORY.as_posix(), empirical_reference="Operation Muon post-comparison only",
                      relative_error=None, physical_prediction=False, encapsulation_proved=False,
                      physical_masses_derived=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)), saved


def encode():
    summary, states = audit()
    def dump(data, **options):
        return (json.dumps(data, sort_keys=True, allow_nan=False, **options)+"\n").encode()
    return {OUTPUT: dump(summary, indent=2), HISTORY: dump(states, indent=1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group(required=True)
    flags.add_argument("--check", action="store_true")
    flags.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat response and continuation")
        for path, raw in outputs.items():
            (ROOT/path).write_bytes(raw)
    for path, raw in outputs.items():
        require(raw == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
