"""Test parent induction, sustained circulation and the family pressure requirements."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import seed_beats, seed_induction
from bhsm.systems.gap_metric import require

MAP = "artifacts/systems/seed_patterns.json"
ROUTES = "artifacts/systems/seed_routes.json"
MIXED = "artifacts/systems/mixed_flow.json"
INPUTS = {
    MAP: "bf3ec425953d5a97a662345d9ba3caf601b197d14af52b7b782b7a4a6bc3a249",
    ROUTES: "52dc2af45eb42b23cf15964c0c6ba1ac91309ebd932a3650d8b473f5655ef09b",
    MIXED: "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
}
OUTPUT = Path("artifacts/systems/seed_induction.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)["results"]


def audit(root=ROOT):
    rows = load(root, MAP)["modes"]
    routes = load(root, ROUTES)
    parent = load(root, MIXED)["induction"]
    results = dict(forward=seed_induction.audit(rows, routes, parent),
                   beats=seed_beats.audit(rows, routes["pressure"]))
    return dict(checkpoint="21ab912d1c296db8ed0e23e30cef8580998e36f1", inputs_sha256_lf=INPUTS,
                assumptions=["round optical reference and transverse shift constraint",
                             "only Maxwell and differential shift vary in the forward test",
                             "Hopf component enters the signed split at unit conversion",
                             "inverse pressure uses the carrier cross term alone",
                             "self test uses one traveling mode per absolute hidden order"],
                results=results, status="conditional parent and pressure tests",
                physical_flow_derived=False, physical_seed_geometry_derived=False,
                correction_selected=False, empirical_reference=None, relative_error=None,
                physical_prediction=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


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
        require(raw == encode(audit()), "repeat materialization")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "seed induction record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
