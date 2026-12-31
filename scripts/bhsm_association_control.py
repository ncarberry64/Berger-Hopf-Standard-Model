"""Keep the -3 pole fixed. Check time sampling and sensitivity of the mean phase."""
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
from scripts import bhsm_moving_association as driver
from bhsm.systems import association_mode as mode


def check(run, sol):
    """Estimate the isolated effect of the occupied diagonal, keeping its source fixed."""
    mean = sol[mode.df.O]
    rows = []
    for j in range(2):
        v = run.bg.ket[j].rows
        w = mean.field.ket[j].rows
        change = sum(np.sum(abs(f.ket[j].rows)**2, axis=(-1, -2)) for f in run.fields.values())
        phase = run.bg.w@np.sum(v.conj()*w, axis=(-1, -2))
        signed = run.bg.w@change+2*phase.real
        slots = mean.trans.slices[2*j]
        diag = mean.trans.diag[slots]
        pivot = diag[np.argmin(abs(diag))]
        predicted = -2*pivot.real*phase.imag/pivot.imag
        rows.append(dict(norm=signed, phase=phase.imag, detuning=pivot.real,
                         fixed_source_estimate=predicted, unexplained=signed-predicted))
    return rows


def control(orders):
    run = mode.build(driver.inputs(), 2, 20, orders)
    sol, motion = mode.quadratic(run, orders)
    mom = mode.deformation_momentum.audit(run, sol)
    rows = check(run, sol)
    info = mode.feedback(run, sol, motion)
    return dict(orders=orders, phases=rows, longitudinal=mom["worst_by_sector"],
                scales=mom["scales"], cubic=info)


if __name__ == "__main__":
    for orders in [(28, 34, 58, 96), (28, 38, 58, 96)]:
        print(json.dumps(driver.prior.prior.previous.clean(control(orders)), allow_nan=False), flush=True)
