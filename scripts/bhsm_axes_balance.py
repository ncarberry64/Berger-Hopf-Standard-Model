"""Evaluate the integrated two-axis constraints using the occupied mean fields."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import os
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_fourth_mean as old
from bhsm.systems import axes_balance as ab
from bhsm.systems.gap_metric import require

BASE = "12c47e787c702e24431fd52c8ad36af84d7faf57"
TARGET = old.fc.path("mean_16.json").with_name("axes_balance.json")


def calculate():
    path = TARGET.with_name("field_exchange.json")
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    doc = json.loads(raw)
    require(sha256(path.with_suffix(".npz").read_bytes()).hexdigest() == doc["sha256"], "angular archive")
    require(tuple(tuple(x) for x in doc["keys"][1:7]) == ab.tr.BEATS, "beat order")
    hashes = {"field_exchange": sha256(raw).hexdigest()}
    results = {}
    for n in (16, 24):
        _, run, info, data, a, digest = old.fc.drv.inputs(n)
        require(tuple(tuple(x["pair"]) for x in info["results"]["quadratic"][:6]) == ab.tr.BEATS,
                "quadratic order")
        hashes[f"even_loads_{n}"] = digest
        sol = old.fc.pairs(run, data)
        columns = old.fc.path(f"columns_{n}.json").read_bytes().replace(b"\r\n", b"\n")
        require(json.loads(columns)["inputs_sha256_lf"] == digest, "same quadratic inputs")
        # Only the linear optical operator on the mean basis is needed at this order.
        sky, _, optical = old.load(n, "optical", sha256(columns).hexdigest())
        hashes[f"fourth_optical_{n}"] = optical
        with np.load(path.with_suffix(".npz"), allow_pickle=False) as f:
            require(np.array_equal(f[f"launch_{n}"], a) and np.max(abs(f[f"zs_{n}"]-run.zs)) < 1.e-13,
                    "same primary solution")
            control = f[f"sharp_whole_{n}"]
            clock = run.bg.w@run.bg.S**4/(run.bg.w@run.bg.S**3)
            require(abs(clock-f[f"rate_{n}"][0]) < 1.e-14, "same normal time")
        results[str(n)] = ab.assess(run, sol, data, sky, control, clock, a)
        row = results[str(n)]
        print(n, "row envelope", row["row_envelope"], "number envelope", row["number_envelope"], flush=True)
    return old.fc.ref.plain(dict(
        checkpoint=BASE, degree=2, hashes=hashes, results=results, pairs=ab.tr.BEATS,
        sectors=["geometry", "Maxwell", "signed spinors", "passing"],
        columns=["lapse", "phi", "psi"], populations=["mean", "primary interference"],
        population_columns=["occupied", "vacancy"],
        checks=["direct A vs archive", "direct B vs reflected A", "reflected sectors",
                "reflected populations", "A angular rows vs earlier shift profiles"],
        positive_phi_phases=ab.PHASE_A, positive_psi_phases=ab.PHASE_B,
        unequal_psi_ratios=ab.RATIO_B, amplitude_divisor=16,
        mirror="psi launch coefficients are complex conjugates of phi",
        end_age=4*np.pi, change="second 2 pi mean less first in mean normal proper time",
        scope="Whole-surface second-degree perturbations with positive psi frequencies -conjugate(z). "
              "Mixed nonzero angular sectors integrate out. No higher-degree or finite-history guarantee.",
        stability_proved=False, physical_prediction=False, formation_selected=False,
        empirical_reference=None, relative_error=None, FULL_BHSM_COMPLETE=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    record = calculate()
    if args.write:
        TARGET.write_bytes(record)
    require(TARGET.read_bytes().replace(b"\r\n", b"\n") == record, "two-axis balance")
    print("Verified", TARGET.name)
