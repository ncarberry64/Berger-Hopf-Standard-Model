"""Test motion, persistence and sensitivity in the continuing optical model."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_motion_history as saved
from bhsm.systems import (motion_mean, motion_path, motion_resonance,
                          motion_return, motion_speed)
from bhsm.systems.gap_metric import require

HISTORY = saved.OUTPUT
DIGEST = "248ef07a0f7c70b9ef692924f5cae749a78bb5c0b1f5965636af16b5dd29eb76"
OUTPUT = Path("artifacts/systems/moving_levels.json")


def load_history(root=ROOT):
    raw = (root/HISTORY).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "matched history digest")
    record = json.loads(raw)
    require(record["inputs_sha256_lf"] == saved.INPUTS, "upstream inputs")
    return record


def audit(root=ROOT):
    e, prev = (saved.load(root, key) for key in (saved.ELECTRON, saved.ORIGIN))
    record = load_history(root)
    spectrum = motion_resonance.audit(e, prev)
    return dict(checkpoint=record["checkpoint"], inputs_sha256_lf={**saved.INPUTS, str(HISTORY.as_posix()): DIGEST},
                results=dict(speed=motion_speed.audit(e, prev), prior_mean=motion_mean.audit(e, prev),
                             field=motion_mean.measure(e, record["periods"], prev["restart"], record["restart"]),
                             resonance=spectrum, flight=motion_return.audit(e, spectrum["candidates"]),
                             path=motion_path.audit(e, prev, record)),
                status="conditional moving-state and recovery tests",
                assumptions=["matched launch resumed at flight 432 with full trace",
                             "finite radial, angular and tensor resolution, fixed winding five",
                             "reflected charge pair and isotropic optical transport",
                             "single moving layer with quarter reflection and no fresh illumination"],
                physical_prediction=False, empirical_reference=None, relative_error=None,
                correction_selected=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = encode(audit())
    if args.write:
        require(raw == encode(audit()), "repeat joint tests")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "joint tests")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
