"""Test the internal shape derivative, parent feedback and conditional mass bounds."""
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

from scripts.bhsm_deformation import clean
from scripts.bhsm_berger_hopf import inputs as original
from bhsm.systems import shape_response
from bhsm.systems.gap_metric import require

BASE = "5458ae39dd9d83e0385e038cd1ceb2d9d69e4a99"
INPUTS = {
    "berger_hopf": "d40ff49d776af04593eedec1b29263ebff35076fcbbf8ca17ee4b8d733902951",
    "operation_muon_family_pauli_20261215": "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"shape_response.json"


def inputs():
    """Reuse the pinned deformation chain and the family calculation."""
    raw = original()
    for key, want in INPUTS.items():
        data = (ROOT/FOLDER/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(data).hexdigest() == want, "changed input "+key)
        raw[key] = json.loads(data)
    return raw


def encode():
    raw = inputs()
    out = dict(checkpoint=BASE, inputs_sha256_lf={**raw["berger_hopf"]["inputs_sha256_lf"], **INPUTS},
               turns=raw["deformation"]["turns"], additional_trips=0,
               status="Conditional shape and stability tests, with Operation Muon used only after the calculation.",
               results=shape_response.audit(raw), physical_prediction=False, empirical_reference="Operation Muon post-comparison only",
               relative_error="results.history.fixed_width.log_average.electron_relative_shortfall", formal_promotion=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat shape response")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
