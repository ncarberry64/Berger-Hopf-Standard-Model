"""Reproduce matched continuation and phase controls from turn 36 only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import recurrence_kick, recurrence_live
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
ORIGIN = "artifacts/systems/cycle_test.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    ORIGIN: "21ce30ec785f1f1cc575f894f4a243ace92ef8232cb9511620ff4ea679f84e32",
}
OUTPUT = Path("artifacts/systems/recurrence_history.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def archive(early, late, kicks):
    return dict(checkpoint="ebdfa5afc5d082043aacd39cec8659946f01dd8b", inputs_sha256_lf=INPUTS,
                early=early, late=late, kicks=kicks, physical_prediction=False,
                formal_promotion=False, FULL_BHSM_COMPLETE=False)


def calculate(root=ROOT):
    e, saved = (load(root, k) for k in (ELECTRON, ORIGIN))
    early = recurrence_live.early(e, saved)
    late = recurrence_live.late(e, early["restart"])
    return archive(early, late, recurrence_kick.audit(e, early, late))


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
