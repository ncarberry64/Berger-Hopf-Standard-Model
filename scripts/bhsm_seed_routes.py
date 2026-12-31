"""Check flow, charge and distributed pressure against the saved seed correction."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import seed_velocity, seed_distributed, seed_split_cost, seed_strain
from bhsm.systems.gap_metric import require

MAP = "artifacts/systems/seed_patterns.json"
MINIMUM = "artifacts/systems/seed_minimum.json"
SPIKES = "artifacts/systems/spikes.json"
MIXED = "artifacts/systems/mixed_flow.json"
FAMILY = "artifacts/systems/operation_muon_family_pauli_20261215.json"
INPUTS = {
    MAP: "bf3ec425953d5a97a662345d9ba3caf601b197d14af52b7b782b7a4a6bc3a249",
    MINIMUM: "289d53620f794d1bbd81549268a5e918d6a1d5d216cc2217e1e93b6da4a697d6",
    SPIKES: "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    MIXED: "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    FAMILY: "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d",
}
OUTPUT = Path("artifacts/systems/seed_routes.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    rows = load(root, MAP)["results"]["modes"]
    prior = load(root, MINIMUM)["results"]
    split = load(root, SPIKES)["results"]["period"]["cases"]["passive"]
    paths = load(root, MIXED)["results"]["paths"]
    shape = load(root, FAMILY)["family"]["shape"]
    velocity = seed_velocity.audit(rows, prior)
    results = dict(strain=seed_strain.metric_test(rows, paths), velocity=velocity,
                   charge=seed_split_cost.charge_check(rows, prior),
                   pressure=seed_split_cost.polynomial_checks(rows, shape),
                   distributed=seed_distributed.audit(rows, prior, split, velocity, shape))
    return dict(checkpoint="5741d803d43e81e7f4235eea81ce39326489db51", inputs_sha256_lf=INPUTS,
                assumptions=["same fixed opening and incident flow for every sector",
                             "conditional identification of a signed split change with Hopf speed",
                             "projected half-density drift and quadratic split-energy multiplier",
                             "local pressure gain in the numerical controls is one",
                             "inverse examples use prescribed moment targets and pulse timing"],
                results=results, status="conditional flow tests and inverse existence",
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "seed routes record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
