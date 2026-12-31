"""Solve for loaded equilibrium and test recovery with the same parent and charged sources."""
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

from bhsm.systems import equilibrium_bend, equilibrium_junction, equilibrium_marker, equilibrium_scale
from bhsm.systems.gap_metric import require

BASE = "6af356db1332890c4d62139c9814efef26aba6d9"
INPUTS = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "circulation": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "forward_pressure": "a4ee439fb71f01825fa10529a72276ee93334ea6876fb622ff0a21c94e279fb1",
    "encapsulation": "5ed731ced8f7cb11ed809bf75eca536d6ae52a2b54b1d4467274cda690001179",
    "selection": "a5f712ae4f3e82ed9d7f79d587a454b6d08af5f4cc824ccc4f0dbf3678372931",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"joint_equilibrium.json"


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
    e, c = raw["electron"], raw["circulation"]
    stationary, models = equilibrium_junction.audit(e, c, raw["forward_pressure"], raw["encapsulation"])
    results = dict(stationary=stationary, scale=equilibrium_scale.audit(models, stationary),
                   bend=equilibrium_bend.audit(models, stationary),
                   marker=equilibrium_marker.audit(e, c, raw["selection"]))
    out = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
               status="Conditional stationary joint solutions and linear recovery tests",
               results=results, physical_prediction=False, empirical_reference=None, relative_error=None,
               formal_promotion=False, physical_boundary_selected=False, encapsulation_proved=False,
               stability_proved=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat joint equilibrium calculation")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
