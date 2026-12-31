"""Follow exchange, magnetic nulls and response on the next trip only."""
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

from bhsm.systems import grounding_cycle as gc, grounding_local, grounding_parent, grounding_stability
from bhsm.systems.gap_metric import require

BASE = "4e6f50121266ea080cfdd15d93633777f651f4e0"
INPUTS = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "particle_identity_history": "86a0ab811790b42b1093cde1f1dfb181cc75b38c4aaa5b30e9729799a6f74ff2",
    "seed_flow": "61475ab2b1d35e84b9dcaf95f66a8f20aa5b18b628631c62d35b06402ae1365b",
    "forward_pressure": "a4ee439fb71f01825fa10529a72276ee93334ea6876fb622ff0a21c94e279fb1",
    "field_reconnection": "a5b8c84250002238f85032fd6ba3478ebfd1807988fca29823bcc28ad952b027",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"grounding.json"
HISTORY = FOLDER/"grounding_history.json"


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
        data = (ROOT/FOLDER/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(data).hexdigest() == want, "changed input "+key)
        raw[key] = json.loads(data)
    return raw


def check_start(raw, local, parent, key, f, info):
    ref = raw["field_reconnection"]["results"]["cases"][key]["full"]
    cuts = local["cases"][key]["occupations"]
    global_row = parent["cases"][key]
    errors = [abs(info["ranges"][k][0]-ref[name]) for k, name in
              [("central", "center_gradient"), ("voltage", "voltage")]]
    errors.append(abs(f["loads"][0].sum()+global_row["charged_net"]))
    for c, a in zip(f["cuts"][0], cuts, strict=True):
        errors += [abs(c[6]-a["net_out"]), max(abs(c[[9, 7, 8]]-a["momentum_out"]))]
    require(max(errors) < 1.e-10, "match both cuts, connection and global rates")
    return max(errors)


def compare_runs(left, right):
    a, b = left["events"]["central"], right["events"]["central"]
    require(a["count"] == b["count"] and left["events"]["axis"]["count"] ==
            right["events"]["axis"]["count"], "refined magnetic brackets")
    return dict(event_phase=max(abs(a["fraction"]-b["fraction"])),
                event_power=max(abs(a["gross_power_to_parent"]-b["gross_power_to_parent"])),
                max_impulse=max(abs(left["strain_momentum_change"]-right["strain_momentum_change"])),
                max_net_out=max(abs(x["net_out"]-y["net_out"]) for x, y in
                                zip(left["cuts"], right["cuts"], strict=True)))


def encode():
    raw = inputs()
    e, old, prior = (raw[k] for k in ("electron", "particle_identity_history", "forward_pressure"))
    starts = {"e": old["trials"]["e"], **old["comparisons"]}
    r = gc.sh.model(e, starts["e"]["model"]["mu"]).layer.r
    with ProcessPoolExecutor(max_workers=5) as pool:
        runs = {(k, fine): pool.submit(gc.step, e, case, fine) for fine in (False, True)
                for k, case in starts.items()}
        local = grounding_local.audit(e, old, prior)
        parent = grounding_parent.audit(e, old, prior)
        stability = grounding_stability.audit(raw["seed_flow"], prior)
        results = {k: job.result() for k, job in runs.items()}
    records, cases, refined, comparisons, ends = {}, {}, {}, {}, {}
    for key in starts:
        for fine, target in [(False, cases), (True, refined)]:
            end, f, h, err = results[key, fine]
            row, record = gc.summary(f, h, err, r.a.lam)
            row["cuts"] = gc.inventory(f["cuts"])
            row["start_error"] = check_start(raw, local, parent, key, f, row)
            if key != "e":
                row["difference"] = gc.difference(f, results["e", fine][1], r.a.lam, r.gauss)
                row["strain_difference"] = gc.strain_difference(f, results["e", fine][1], r.a.lam)
                row["extra_transfer"] = gc.extra_transfer(h, results["e", fine][2])
            target[key] = row
            if not fine:
                ends[key], records[key] = end, record
            else:
                tests = compare_runs(cases[key], row)
                tests["trace"] = gc.compare(records[key], record)
                tests["end_state"] = max(abs(np.subtract(ends[key]["state"], end["state"])))
                if key != "e":
                    x, y = [s[key]["difference"]["components"] for s in [cases, refined]]
                    tests["ratio_change"] = {k: abs(x[k]["ratio"]-y[k]["ratio"]) for k in x}
                comparisons[key] = tests
    flags = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, original_case="e", initial_turn=1431,
                 turns=1432, formal_promotion=False, physical_prediction=False, empirical_reference=None,
                 relative_error=None, physical_boundary_selected=False, physical_occupation_selected=False,
                 physical_masses_derived=False, grounding_verified=False, stability_proved=False,
                 encapsulation_proved=False, FULL_BHSM_COMPLETE=False)
    history = dict(**flags, trials={"e": ends.pop("e")}, comparisons=ends, preparation=old["preparation"])
    cycle = dict(cases=cases, refined=refined, resolution=comparisons, record=records["e"],
                 duration=gc.T, coupling=r.a.lam, cells=[384, 768])
    out = dict(**flags, additional_trips=1, status="Optical exchange and conditional recovery tests",
               results=dict(local=local, parent=parent, stability=stability, cycle=cycle))
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode(),
            HISTORY: (json.dumps(history, sort_keys=True, indent=1, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat grounding calculation")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
