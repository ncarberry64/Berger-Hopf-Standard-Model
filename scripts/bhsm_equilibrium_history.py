"""Reproduce the dynamic equilibrium comparisons after trip 864."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import equilibrium_live, equilibrium_probe
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
ORIGIN = "artifacts/systems/motion_history.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    ORIGIN: "248ef07a0f7c70b9ef692924f5cae749a78bb5c0b1f5965636af16b5dd29eb76",
}
OUTPUT = Path("artifacts/systems/equilibrium_history.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode()


def archive(data):
    return dict(checkpoint="aed88391fe33ace4031788623e67f3b9cd3d733e", inputs_sha256_lf=INPUTS,
                **data, physical_prediction=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


def calculate(root=ROOT):
    e, saved = (load(root, k) for k in (ELECTRON, ORIGIN))
    cases = {k: equilibrium_live.run(e, saved, k) for k in equilibrium_live.CASES}
    probes = {k: equilibrium_probe.run(e, saved, k) for k in equilibrium_probe.PROBES}
    return archive(dict(cases=cases, probes=probes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = encode(calculate())
    if args.write:
        (ROOT/OUTPUT).write_bytes(raw)
    require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "continued history")
    print("Verified", OUTPUT.as_posix())
