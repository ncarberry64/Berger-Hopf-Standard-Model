"""Check the local -3 stress and volume work beyond the inherited spectral orders."""
import os
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

import numpy as np
from scripts import bhsm_replacement_work as driver
from bhsm.systems import deformation_fields as df, deformation_matter as dm
from bhsm.systems.gap_metric import require


def refine(n=32):
    raw = driver.inputs()
    mode = driver.mode
    a, state = mode.cp.fp.ec.build(raw["electron"], raw["circulation"])
    saved = raw["moving_association"]["results"]["resolutions"][-1]["modes"][1]
    orders = (n, n+8, 2*n+24, n, 2*n+32, n)
    resp = mode.cp.Response(a, state, orders)
    x = resp.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    center = complex(saved["frequency"], saved["growth"])
    z, v = mode.rf.residue(resp.d, center, x)
    require(abs(z-center) < .01*center.imag, "same slow pole")
    w = v/v[np.argmax(abs(v[:resp.d.n]))]
    bg = df.background(resp)
    first = df.fundamental(bg, resp, z)
    fields = df.first_fields(bg, resp, first, w)
    dm.start(bg, resp, fields, w)
    run = NS(response=resp, bg=bg, w=w, z=z, fields={k:fields[k] for k in (df.A, df.neg(df.A))})
    cut = driver.cut.measure(run)
    bulk = driver.work.assess(driver.work.fields(run))
    return dict(orders=orders, growth=z.imag, frequency=z.real, work=bulk["per_cycle"],
                sweep=cut["sweep"], projected=cut["projected_sweep"], gap=cut["local_constraint_gap"],
                bulk_checks=bulk["checks"], cut_checks=cut["checks"])


if __name__ == "__main__":
    for n in (32, 36):
        result = refine(n)
        print(json.dumps(driver.prior.prior.prior.previous.clean(result), allow_nan=False, indent=2), flush=True)
