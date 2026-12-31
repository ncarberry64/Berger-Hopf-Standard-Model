"""Resolve two independent three-mode angular responses on the original moving surface."""
from pathlib import Path
import argparse
import json
import os
import sys
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_even_response as prev
from bhsm.systems import mixed_bends as mb, deformation as de
from bhsm.systems.gap_metric import require

BASE = "12c47e787c702e24431fd52c8ad36af84d7faf57"
TARGET = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/"mixed_bends.json"


def record(pair, c):
    residual = abs(c.gradient.sum(axis=0)).max()
    scale = abs(c.gradient).max()
    return dict(labels=pair, key=c.key, frequency=de.pair(c.z),
                waveform=de.pack(c.test, c.wave, c.trans, c.matter),
                checks=c.checks, rigid=de.pair(c.omitted), gradient=de.pair(c.gradient),
                gradient_error=residual, gradient_scale=scale,
                norm_spin=np.linalg.norm(c.matter),
                norms={k: np.linalg.norm(c.wave[getattr(c.test.ix, k)]) for k in mb.df.NAMES})


def run(n):
    _, r, _, _, a, digest = prev.inputs(n)
    print("Start", n, r.orders, flush=True)
    rows = []
    for sign in (1, -1):
        cases = mb.solve(r, sign)
        batch = [record(p, c) for p, c in cases.items()]
        print(n, sign, max(v["gradient_error"] for v in batch),
              max(max(abs(c.omitted), default=0.) for c in cases.values()), flush=True)
        rows.extend(batch)
        del cases
    archive = dict(orders=r.orders, launch=a, inputs_sha256_lf=digest,
                   frequencies=de.pair(r.zs), rows=rows)
    _, change = mb.mixed_forms(r, archive)
    claim = mb.certificate(*change)
    require(claim and claim["lower"] > 0, "positive mixed shear contribution")
    print(n, "Mixed shear margins", claim, flush=True)
    print(n, "Launch", mb.diagnostic(r, archive), flush=True)
    return archive


def native(obj):
    if isinstance(obj, (np.ndarray, np.generic)):
        return obj.tolist()
    raise TypeError(type(obj))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = dict(checkpoint=BASE, results={}, full_nonlinear_solution=False,
                physical_prediction=False, stability_proved=False, FULL_BHSM_COMPLETE=False)
    for n in (16, 24):
        data["results"][str(n)] = run(n)
    raw = (json.dumps(data, default=native, sort_keys=True, allow_nan=False)+"\n").encode()
    if args.write:
        TARGET.write_bytes(raw)
    require(TARGET.read_bytes().replace(b"\r\n", b"\n") == raw, "mixed harmonics")
    print("Verified", TARGET.name)
