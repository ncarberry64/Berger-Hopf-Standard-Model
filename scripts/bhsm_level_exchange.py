"""Test the remaining cost of level interference and possible steady alternatives."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_level_exchange_history as saved
from bhsm.systems import (exchange_budget, exchange_price, exchange_shear,
                          exchange_steady, exchange_support)
from bhsm.systems.gap_metric import require

HISTORY = saved.OUTPUT
DIGEST = "889a233c40bcf6e979174bb591e2fd5fe56c2d846a1c1fe78663b1f1db516baa"
OUTPUT = Path("artifacts/systems/level_exchange.json")


def load_history(root=ROOT):
    raw = (root/HISTORY).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "matched history digest")
    record = json.loads(raw)
    require(record["inputs_sha256_lf"] == saved.INPUTS, "upstream inputs")
    return record


def audit(root=ROOT):
    e, prev = (saved.load(root, key) for key in (saved.ELECTRON, saved.ORIGIN))
    record = load_history(root)
    budget = exchange_budget.audit(e, prev)
    return dict(checkpoint=record["checkpoint"], inputs_sha256_lf={**saved.INPUTS, str(HISTORY.as_posix()): DIGEST},
                results=dict(support=exchange_support.audit(e), budget=budget,
                             resolution=exchange_price.angular_resolution(e, budget["positive"]),
                             shear=exchange_shear.audit(e, prev), steady=exchange_steady.audit(e, record),
                             price=exchange_price.audit(e, prev, record)),
                status="conditional level exchange and periodic work tests",
                assumptions=["matched launch resumed at flight 288 with full trace",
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
