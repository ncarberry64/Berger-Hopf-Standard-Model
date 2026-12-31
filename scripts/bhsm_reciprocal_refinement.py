"""Check the slow pole close to -3 beyond the resolutions in reciprocal_flow.json."""
import json
import os
from hashlib import sha256
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

import numpy as np
from scipy import linalg as la
from scripts import bhsm_reciprocal_flow as driver
from bhsm.systems import contact_population, contact_release, coupled_response
from bhsm.systems import electron_relative, reciprocal_flow, timing_feedback
from bhsm.systems.gap_metric import require


SOURCE = "b50603abd0574be7cf9f829e7cb3f4ebaeb826f98cb00501f108f2a9927bfafd"
ORDERS = (28, 36, 80, 28, 88, 28)


def refine(a, state, old, raw):
    response = coupled_response.Response(a, state, ORDERS)
    d = response.d
    initial = response.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    center = complex(old["frequency"], old["growth"])
    z, v = reciprocal_flow.residue(d, center, initial)
    gradient = raw["joint_equilibrium"]["results"]["marker"]["charge_y_derivative"]
    u = v[:d.r]
    coefficient = (u.T@(response.g@initial))/(u.T@(response.g@u))
    circle = abs(coefficient*(response.observable(gradient).sum(axis=0)@v))
    full, _ = contact_release.lifts(response)
    h, _, rows = contact_release.reduced(response, full, v[:, None])
    data, _ = contact_release.section(h, rows)
    prior = raw["electron_integration"]["results"]
    norm = la.norm(v[:d.n])
    reading = electron_relative.measure(response, z, d.scale*v/norm, prior["profile"], prior["observer"])
    charge = abs(coefficient)*norm*reading["energy"]
    residual = max(max(abs(d.h@v-z*(d.g@v))), abs(timing_feedback.dipole(response, v, z)),
                   max(abs(response.constraints@u)), max(response.checks.values()))
    require(residual < 1.e-8 and z.imag > 0 and abs(z-center) < .01*center.imag,
            "projected pole at increased order")
    require(data["lower_bound"] > .999 and abs(circle/old["phase_circumference"]-1) < .01,
            "surviving circumference response")
    return dict(frequency=z.real, growth=z.imag, change=abs(z-center), lower_bound=data["lower_bound"],
                circumference=circle, charge=charge, charge_ratio=charge/old["phase_charge_at_flow_level"],
                residual=residual)


def check():
    raw = driver.inputs()
    payload = (ROOT/driver.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(payload).hexdigest() == SOURCE, "order-24 results changed")
    cases = json.loads(payload)["results"]["cases"]
    a, state = coupled_response.fp.ec.build(raw["electron"], raw["circulation"])
    other, _ = contact_population.matched(state[3], 4.5/a.lam, 128)
    result = {}
    for key, population in (("saved", state[3]), ("matched", other)):
        current = (*state[:3], population, state[4])
        old = cases[key]["resolutions"][-1]["modes"][2]
        result[key] = refine(a, current, old, raw)
    return driver.prior.previous.clean(dict(cases=result, orders=ORDERS,
                scope="Targeted resolution check on a projected mode of the fixed phase release",
                physical_prediction=False, empirical_reference=None, relative_error=None,
                nonlinear_stability_established=False))


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2, allow_nan=False))
