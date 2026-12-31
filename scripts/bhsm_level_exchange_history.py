"""Reproduce level exchange from the saved end of trip 288."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import exchange_levels
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
ORIGIN = "artifacts/systems/recurrence_history.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    ORIGIN: "371ea747704c94134ceb4888a4b7babe24518e177df1ddb037712cee114cefbc",
}
OUTPUT = Path("artifacts/systems/level_exchange_history.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode()


def archive(data):
    return dict(checkpoint="2f6c975d18565533a7d9d38a00af098e40d3bf5e", inputs_sha256_lf=INPUTS,
                **data, physical_prediction=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


def calculate(root=ROOT):
    e, saved = (load(root, k) for k in (ELECTRON, ORIGIN))
    return archive(exchange_levels.run(e, saved))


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
