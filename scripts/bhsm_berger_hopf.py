"""Check how internal weights and spatial Hopf shear enter the saved response."""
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

from scripts.bhsm_deformation import clean, inputs as original
from bhsm.systems import berger_hopf
from bhsm.systems.gap_metric import require

BASE = "fd6128b984ee3fe0e0444670475fe4a4a89267d6"
INPUTS = {
    "deformation": "44969c7049280a2c68b89b7e03ed0c1e61e8301dae9c02045032a5c26cf92e20",
    "baseline": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"berger_hopf.json"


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
    out = dict(checkpoint=BASE, inputs_sha256_lf={**raw["deformation"]["inputs_sha256_lf"], **INPUTS},
               turns=raw["deformation"]["turns"], additional_trips=0,
               status="Conditional internal and spatial sensitivity in the saved smooth branch.",
               results=berger_hopf.audit(raw), physical_prediction=False, empirical_reference=None,
               relative_error=None, formal_promotion=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat internal and spatial controls")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
