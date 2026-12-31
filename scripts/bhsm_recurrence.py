"""Test simultaneous charge separation, angular recurrence and pressure balance."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_recurrence_history as saved
from bhsm.systems import (recurrence_charge, recurrence_joint, recurrence_levels,
                          recurrence_maxwell, recurrence_pressure)
from bhsm.systems.gap_metric import require

HISTORY = saved.OUTPUT
DIGEST = "371ea747704c94134ceb4888a4b7babe24518e177df1ddb037712cee114cefbc"
OUTPUT = Path("artifacts/systems/recurrence.json")


def load_history(root=ROOT):
    raw = (root/HISTORY).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "matched history digest")
    record = json.loads(raw)
    require(record["inputs_sha256_lf"] == saved.INPUTS, "upstream inputs")
    return record


def audit(root=ROOT):
    e, prev = (saved.load(root, key) for key in (saved.ELECTRON, saved.ORIGIN))
    record = load_history(root)
    return dict(checkpoint=record["checkpoint"], inputs_sha256_lf={**saved.INPUTS, str(HISTORY.as_posix()): DIGEST},
                results=dict(charge=recurrence_charge.audit(e, prev), levels=recurrence_levels.audit(e),
                             pressure=recurrence_pressure.audit(e), maxwell=recurrence_maxwell.audit(e),
                             joint=recurrence_joint.audit(e, record)),
                status="conditional spectral and finite return tests",
                assumptions=["matched launch resumed at flight 36 with full trace",
                             "finite radial, angular and tensor resolution, fixed winding five",
                             "reflected charge pair and isotropic optical transport",
                             "single moving layer with quarter reflection and no fresh illumination"],
                physical_prediction=False, empirical_reference=None, relative_error=None,
                correction_selected=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = saved.encode(audit())
    if args.write:
        require(raw == saved.encode(audit()), "repeat joint tests")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "joint tests")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
