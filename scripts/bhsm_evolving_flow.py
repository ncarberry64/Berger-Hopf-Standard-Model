"""Test formation, recovery and the changing shape of the parent from the saved joint state."""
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

from bhsm.systems import formation_inventory, formation_jump, formation_phase, formation_release, formation_shear
from bhsm.systems.gap_metric import require

BASE = "6cf78f25b7c922ad7066fdc1b7c00800262f38fe"
INPUTS = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "circulation": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "joint_equilibrium": "18693d94914fbd44b7544b4324522c74d070cc31bb77e0efa652b1cf90464ac5",
    "formation_flow": "2fc6aa60ce02bffeda00ba5b0683df35ef73519f7bdf98caac78405c20967a44",
    "grounding_history": "45092718d37f13730a9cceaae9c94ac2bcb6f190af717484f4ce5d90fb15646d",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"evolving_flow.json"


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
    joint = raw["joint_equilibrium"]
    require(joint["turns"] == raw["grounding_history"]["turns"] == 1432, "restart retained")
    results = dict(inventory=formation_inventory.audit(joint, c, raw["formation_flow"]),
                   angular_jump=formation_jump.audit(joint),
                   release=formation_release.audit(joint, e, c),
                   phase=formation_phase.audit(e, c, joint), shear=formation_shear.audit())
    out = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
               status="Conditional formation bounds, linear releases and first transverse response",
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
        require(outputs == encode(), "repeat evolving flow calculation")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
