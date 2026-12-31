"""Moving cap charge and current through the actual sixth mean."""
from pathlib import Path
import os
import sys

if __name__ == "__main__":
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_two_cap_charge as caps, bhsm_sixth_base as base

import numpy as np


def compute(n):
    grid = {16: 50, 24: 62}[n]
    state = base.inputs(n)
    data, doc, digest = base.read(f"mean{grid}", n)
    base.require(doc["diagnostics"]["raw_fifth"] == state.digest, "same retarded history")
    base.require(tuple(tuple(x["key"]) for x in doc["results"]) == base.KEYS, "sixth mean order")
    base.require(np.allclose(data["zs"], state.r.zs, rtol=0, atol=1.e-13), "same frequencies")
    base.require(np.array_equal(data["launch"], state.a/64), "same reference launch")
    base.f.attach(state.r, state.fields, base.f.sector(state.r, 0), base.KEYS, data)
    report = caps.analyze(state.r, state.fields, state.a, base.KEYS)
    return dict(mean_sha256_lf=digest, grid=grid, fifth_sha256_lf=state.digest, **report)


if __name__ == "__main__":
    args = base.arguments(__doc__)
    n = args.primary
    raw = caps.encode({str(n): compute(n)}, "sixth")
    target = caps.TARGET.with_name(f"tc_six_{n}.json")
    if args.write:
        target.write_bytes(raw)
    base.require(target.read_bytes().replace(b"\r\n", b"\n") == raw, target.name)
    print("Wrote" if args.write else "Verified", target.name)
