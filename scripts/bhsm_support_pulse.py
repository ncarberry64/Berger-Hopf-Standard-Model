"""Check gravity-topology step counts and the minimum support ratio."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import support_pulse
from bhsm.systems.gap_metric import require

CONTACT = "artifacts/systems/forward_contact.json"
INPUTS = {CONTACT: "978bb851bf52b08f21158c9ffcfd6c628ad9cb217f7120ea5591a846b86064ba"}
OUTPUT = Path("artifacts/systems/support_pulse.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    previous = load(root, CONTACT)
    require(not previous["physical_outcome_selected"], "no transition inferred from the strip")
    return dict(checkpoint="3a15f8e787a8acfc71e6ac9a1d5b5b97c0cba0a8", inputs_sha256_lf=INPUTS,
                status="owner definition of the support ratio and conditional accounting checks",
                assumptions=["the seed leaves the gravity topology and returns, one step per change",
                             "minimum support needed to hold geometry divided by total cycle supply",
                             "timing controls use arbitrary units and no carryover between phases",
                             "the positive-duration bound concerns the old skin lapse only"],
                results=support_pulse.audit(previous["results"]),
                physical_alpha_derived=False, physical_cycle_derived=False,
                support_measure_selected=False, minimum_support_derived=False,
                physical_prediction=False, empirical_reference=None,
                relative_error=None, FULL_BHSM_COMPLETE=False, formal_promotion=False)


def stable(data):
    if isinstance(data, dict):
        return {k: stable(v) for k, v in data.items()}
    if isinstance(data, list):
        return [stable(v) for v in data]
    if isinstance(data, float):
        return float(format(data, ".10g"))
    return data


def encode(data):
    return (json.dumps(stable(data), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = encode(audit())
    if args.write:
        require(raw == encode(audit()), "repeat materialization")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "support pulse record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
