"""Resolve the quadratic parent shapes and the first-harmonic cubic feedback."""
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
sys.path.insert(0, str(ROOT/"src"))

import numpy as np

from bhsm.systems import deformation
from bhsm.systems.gap_metric import require

BASE = "6dffbdb1f2c4690257a620438c5d517a0a3816bc"
INPUTS = {
    "timing": "47ab288cc1c02781e845b850c257c093ec62d2a8c0abb8307d1e27e7f7b6ddd8",
    "coupled_response": "8ee2ec49ef136bdabfad080c16acd29ee6d89532240604ccf4d9c761c25e6eca",
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "circulation": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "joint_equilibrium": "18693d94914fbd44b7544b4324522c74d070cc31bb77e0efa652b1cf90464ac5",
    "evolving_flow": "6b93fc38fc05e31072a66c2f34b97530b8d63c5f2f52d8c44c330b2c49cda5af",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"deformation.json"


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


def encode():
    raw = inputs()
    require(raw["coupled_response"]["turns"] == 1432, "retain the restart")
    results = deformation.audit(raw)
    out = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
               status="Conditional deformation and small-amplitude response in the finite projection.",
               results=results, physical_prediction=False, empirical_reference=None, relative_error=None,
               formal_promotion=False, physical_boundary_selected=False, encapsulation_proved=False,
               stability_proved=False, full_gravity_solved=False, formation_selected=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat deformation calculation")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
