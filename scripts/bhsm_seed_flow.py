"""Directional contact, correlated initial radiation and motion through both angles."""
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

from bhsm.systems import seed_launch, seed_phase, seed_redirect, seed_tilt
from bhsm.systems.gap_metric import require

BASE = "284e993d4cc520fb0635a9f920c06d1ca6da987f"
INPUTS = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "forward_pressure": "a4ee439fb71f01825fa10529a72276ee93334ea6876fb622ff0a21c94e279fb1",
    "formation_flow": "2fc6aa60ce02bffeda00ba5b0683df35ef73519f7bdf98caac78405c20967a44",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"seed_flow.json"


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
    e, prior, formation = raw["electron"], raw["forward_pressure"], raw["formation_flow"]
    require(prior["turns"] == formation["turns"] == 1431, "same stop")
    results = dict(redirect=seed_redirect.audit(), tilt=seed_tilt.audit(e), phase=seed_phase.audit(),
                   launch=seed_launch.audit(prior, formation))
    out = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1431, additional_trips=0,
               status="conditional initial-state bound and two-angle contact comparisons",
               assumptions=["optical reference comparisons, no identification of the physical seed",
                            "separate charged, gravitational and moving-contact variations",
                            "no measured coupling or pressure calibration"],
               results=results, physical_prediction=False, empirical_reference=None, relative_error=None,
               physical_boundary_selected=False, pressure_origin_derived=False, stability_proved=False,
               formation_proved=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat seed study")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
