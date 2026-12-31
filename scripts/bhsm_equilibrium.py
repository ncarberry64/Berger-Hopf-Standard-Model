"""Audit the onset of charge protection, pressure balance and stability during buildup."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_equilibrium_history as saved
from bhsm.systems import (equilibrium_balance, equilibrium_limit, equilibrium_origin,
                          equilibrium_stability, equilibrium_surface)
from bhsm.systems.gap_metric import require

HISTORY = saved.OUTPUT
DIGEST = "3d4c836461c6fb92b9d8b88d97727284fc898c490939457f6c4de439ad99e62e"
BASE = "artifacts/systems/moving_levels.json"
BASE_DIGEST = "9665b460727910d86accd4e40484123a79b043d8bfe3cee2aea35e24e5223160"
OUTPUT = Path("artifacts/systems/equilibrium.json")


def load_history(root=ROOT):
    raw = (root/HISTORY).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "matched history digest")
    record = json.loads(raw)
    require(record["inputs_sha256_lf"] == saved.INPUTS, "upstream inputs")
    return record


def audit(root=ROOT):
    e, prev = (saved.load(root, key) for key in (saved.ELECTRON, saved.ORIGIN))
    record = load_history(root)
    raw = (root/BASE).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == BASE_DIGEST, "prepared motions")
    inputs = {**saved.INPUTS, **equilibrium_origin.INPUTS, HISTORY.as_posix(): DIGEST, BASE: BASE_DIGEST}
    return dict(checkpoint=record["checkpoint"], inputs_sha256_lf=inputs,
                results=dict(origin=equilibrium_origin.audit(e, prev, root),
                             limit=equilibrium_limit.audit(e, prev),
                             stability=equilibrium_stability.audit(e, json.loads(raw)),
                             surface=equilibrium_surface.audit(e, prev, record),
                             balance=equilibrium_balance.audit(e, prev, record, root)),
                status="protected motion over a finite interval, encapsulation time unresolved",
                assumptions=["dynamic equilibrium marks encapsulation",
                             "finite radial, angular and tensor resolution, fixed winding five",
                             "reflected charge pair and isotropic optical transport",
                             "single moving layer with quarter reflection and no fresh illumination",
                             "one reconstruction at trip 864 compared with controls"],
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
