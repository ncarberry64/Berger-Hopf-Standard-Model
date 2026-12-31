"""Check the electron, surrounding flow and responding parent against the saved states."""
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
sys.path.insert(0, str(ROOT))

import numpy as np

from scripts.bhsm_deformation import INPUTS as PREVIOUS, inputs as previous_inputs
from bhsm.systems.gap_metric import require

BASE = "72bfea87f9e8f3ef22fac6d28df2564e37398869"
INPUTS = {
    "deformation": "44969c7049280a2c68b89b7e03ed0c1e61e8301dae9c02045032a5c26cf92e20",
    "parent_patterns_history": "fe97b61551c9ce1f7df595653593f0a407dde662ea9b436c2e94b38a39f3466e",
    "sustained_motion_history": "910d54e8475c09c139d24c6bcfaa0fc0fd771824573ef701b7ced6c8824b32b1",
    "particle_identity_history": "86a0ab811790b42b1093cde1f1dfb181cc75b38c4aaa5b30e9729799a6f74ff2",
    "grounding_history": "45092718d37f13730a9cceaae9c94ac2bcb6f190af717484f4ce5d90fb15646d",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"electron_integration.json"


def inputs():
    """Read the pinned deformation chain and existing moving histories without advancing them."""
    raw = previous_inputs()
    for key, want in INPUTS.items():
        data = (ROOT/FOLDER/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(data).hexdigest() == want, "changed input "+key)
        raw[key] = json.loads(data)
    require(raw["deformation"]["inputs_sha256_lf"] == PREVIOUS, "same deformation inputs")
    require(raw["deformation"]["turns"] == raw["grounding_history"]["turns"] == 1432,
            "retain the saved restart")
    return raw


def clean(x):
    if isinstance(x, (float, np.floating)):
        return float(f"{x:.12g}")
    if isinstance(x, (np.generic, np.ndarray)):
        return clean(x.tolist())
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return list(map(clean, x))
    return x


def encode():
    from bhsm.systems import electron_integration

    raw = inputs()
    out = dict(checkpoint=BASE, inputs_sha256_lf={**PREVIOUS, **INPUTS},
               turns=raw["grounding_history"]["turns"], additional_trips=0,
               status="Conditional electron tests in the smooth geometry and moving optical histories.",
               results=electron_integration.audit(raw), physical_prediction=False,
               empirical_reference=None, relative_error=None, formal_promotion=False,
               encapsulation_proved=False, stability_proved=False, formation_selected=False,
               full_gravity_solved=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat electron integration")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
