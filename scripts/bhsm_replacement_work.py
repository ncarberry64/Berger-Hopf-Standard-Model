"""Reproduce leading work, stored energy and the motion of the signed zero."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_moving_association as prior
from bhsm.systems import association_mode as mode, replacement_cut as cut
from bhsm.systems import replacement_work as work, replacement_optical as optical
from bhsm.systems.gap_metric import require

BASE = "95ba4e9c13ac5f3f5db9772ce242182d0682c706"
INPUTS = dict(prior.INPUTS,
              moving_association="28535afb092fbf6f13a9b4adfc8f0de5d0dc84145e6a12997512630a155eb1ac",
              association_exchange="ea811f157c29829a38c16306481f0cb8109f96ec1f140c786af022f8ac57c6eb",
              association_timing="d8d533b3b6f354e712da0d3e52a491c3cfa152f613b33bc5b2ab3ebe0d9d5677")
OUTPUT = Path("artifacts/systems/replacement_work.json")


def inputs():
    raw = prior.inputs()
    for key in ("moving_association", "association_exchange", "association_timing"):
        data = (ROOT/OUTPUT.parent/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(data).hexdigest() == INPUTS[key], key)
        old = json.loads(data)
        require(old["inputs_sha256_lf"] == prior.INPUTS and old["turns"] == 1432, "history chain")
        raw[key] = old
    return raw


def sample(raw, n, i):
    run = mode.linear(raw, i, n)
    state = work.fields(run)
    bulk = work.assess(state)
    coarse = optical.measure(run, n+12, 2*n+12)
    fine = optical.measure(run, n+20, 2*n+20)
    region = cut.measure(run)
    projected = bulk["projections"]["all"]["optical"]
    checks = dict(projection=max(abs(v-fine["whole"][k]) for k, v in projected.items()),
                  reference=abs(fine["whole"]["reference"]-state.ref),
                  storage=abs(fine["whole"]["storage"]-state.stores["optical"]),
                  refinement=max(abs(fine[k][x]-coarse[k][x]) for k in ("whole", "crossing", "resident")
                                 for x in fine[k]))
    old = raw["association_exchange"]["results"]["resolutions"]
    match = next((r for r in old if r["index"] == i and r["n"] == n), None)
    if match is not None:
        checks["previous"] = max(abs(match["fine"][k][0]-fine[k]["reference"])
                                 for k in ("whole", "crossing", "resident"))
    require(max(*checks.values(), *bulk["checks"].values(), *fine["checks"].values()) < 1.e-7,
            "work and storage in the projected fields")
    row = dict(n=n, index=i, frequency=run.z.real, growth=run.z.imag, bulk=bulk,
               checks=checks, optical=fine, region=region)
    print(n, i, bulk["per_cycle"]["required"], region["local_constraint_gap"], flush=True)
    return state, work.shape_columns(run), row


def audit(raw):
    rows = []
    for n in (16, 20, 24, 28):
        states, shapes, modes = zip(*(sample(raw, n, i) for i in (1, 2, 0)))
        mix = work.mixtures(states)
        norms = work.positive_norms(states, shapes)
        print("Mixtures", n, mix["metric_spectrum"], norms["shear"]["intervals"][0],
              norms["charge"]["intervals"][0], flush=True)
        rows.append(dict(n=n, modes=modes, mixtures=mix, shapes=norms))
    return dict(resolutions=rows)


def encode():
    report = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
                  status="Quadratic work of the first harmonic. Fixed optical gauge and retarded directions.",
                  results=audit(inputs()), empirical_reference=None, relative_error=None,
                  physical_prediction=False, formal_promotion=False, full_nonlinear_solution=False,
                  formation_selected=False, physical_seed_identified=False, stability_proved=False,
                  encapsulation_proved=False, FULL_BHSM_COMPLETE=False)
    clean = prior.prior.prior.previous.clean
    return (json.dumps(clean(report), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        require(data == encode(), "repeat computation")
        (ROOT/OUTPUT).write_bytes(data)
    require(data == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "compare result")
    print("Verified", OUTPUT.as_posix())


if __name__ == "__main__":
    main()
