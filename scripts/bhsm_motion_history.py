"""Reproduce the moving state from the saved end of trip 432."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import motion_live
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
ORIGIN = "artifacts/systems/level_exchange_history.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    ORIGIN: "889a233c40bcf6e979174bb591e2fd5fe56c2d846a1c1fe78663b1f1db516baa",
}
OUTPUT = Path("artifacts/systems/motion_history.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode()


def archive(data):
    return dict(checkpoint="c7843c4f1c542fd6a059da3559fac80d4d29ed8a", inputs_sha256_lf=INPUTS,
                **data, physical_prediction=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


def calculate(root=ROOT):
    e, saved = (load(root, k) for k in (ELECTRON, ORIGIN))
    return archive(motion_live.run(e, saved))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = encode(calculate())
    if args.write:
        require(raw == encode(calculate()), "repeat continuation")
        (ROOT/OUTPUT).write_bytes(raw)
    require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "continued history")
    print("Verified", OUTPUT.as_posix())
