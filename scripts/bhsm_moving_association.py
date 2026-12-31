"""Check moving charge and marked optical paths with all three responses present."""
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

import numpy as np
from scripts import bhsm_reciprocal_flow as prior
from bhsm.systems import association_rest, association_knot, association_mode as mode
from bhsm.systems import association_slip as slip, timing_feedback
from bhsm.systems.gap_metric import require

BASE = "41cdb9956538c4d48d5c221428da4ad99509fa0c"
INPUTS = {**prior.INPUTS, "reciprocal_flow": "b50603abd0574be7cf9f829e7cb3f4ebaeb826f98cb00501f108f2a9927bfafd"}
OUTPUT = Path("artifacts/systems/moving_association.json")


def inputs():
    raw = prior.inputs()
    data = (ROOT/prior.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == INPUTS["reciprocal_flow"], "reciprocal checkpoint")
    old = json.loads(data)
    require(old["inputs_sha256_lf"] == prior.INPUTS and old["turns"] == 1432, "smooth restart chain")
    raw["reciprocal_flow"] = old
    return raw


def sample(raw, total, n, index, columns):
    run = mode.build(raw, index, n) if n <= 20 else mode.linear(raw, index, n)
    d = run.response.d
    residual = max(max(abs(d.h@run.w-run.z*(d.g@run.w))),
                   abs(timing_feedback.dipole(run.response, run.w, run.z)),
                   max(abs(run.response.constraints@run.w[:d.r])))
    require(residual < 1.e-8 and run.z.imag > 0, "linear equations and constraints")
    low = slip.measure(run, total, 2*n+17)
    high = slip.measure(run, total, 2*n+49, columns)
    out = dict(index=index, frequency=run.z.real, growth=run.z.imag, linear_residual=residual,
               coarse=low, fine=high)
    if n <= 20:
        sol, motion = mode.quadratic(run, mode.ORDERS[n])
        quad = mode.diagnostics(run, sol, motion)
        quad["change_per_return"] = quad["sign_change"]*np.expm1(4*np.pi*run.z.imag)
        out.update(orders=mode.ORDERS[n], quadratic=quad,
                   graph=association_knot.measure(run, sol, amplitude=1.e-5),
                   cubic=mode.feedback(run, sol, motion))
        out["nonlinear_pass"] = max(*quad["checks"].values(), *out["cubic"]["checks"].values()) < 5.e-8
    print("Resolved", n, index, high["full"]["dispersion_fraction"], high["continuous_loss_slope"],
          out.get("nonlinear_pass"), flush=True)
    return out


def audit(raw):
    a, state = mode.cp.fp.ec.build(raw["electron"], raw["circulation"])
    rest = association_rest.audit(a, state)
    total = 2*rest["cases"]["saved"]["inventory"]["initial"]
    runs = []
    for n in (16, 20, 24, 28):
        columns = []
        modes = [sample(raw, total, n, index, columns) for index in (1, 2)]
        runs.append(dict(n=n, modes=modes, mixture=slip.mixture(columns)))
    return dict(rest=rest, resolutions=runs)


def encode():
    report = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
                  status="Conditional marked-path and charge comparison. Failed nonlinear checks retained.",
                  results=audit(inputs()), empirical_reference=None, relative_error=None,
                  physical_prediction=False, formal_promotion=False, full_nonlinear_solution=False,
                  formation_selected=False, physical_seed_identified=False, stability_proved=False,
                  encapsulation_proved=False, FULL_BHSM_COMPLETE=False)
    return (json.dumps(prior.prior.previous.clean(report), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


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
