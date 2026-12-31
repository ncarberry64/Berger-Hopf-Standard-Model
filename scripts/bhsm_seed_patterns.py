"""Rebuild the conditional seed pattern search from four saved ledgers and a horizon check."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import seed_collision, seed_patterns
from bhsm.systems.gap_metric import require

BUNDLE = "artifacts/BHSM_aether_hybrid_standard_model_bundle_v15_53.json"
FLAVOR = "artifacts/BHSM_aether_hybrid_flavor_spectrum_v15_54.json"
PREVIOUS = "artifacts/systems/carried_support.json"
HORIZON = "artifacts/BHSM_black_hole_de_envelopment_transfer_v11_2.json"
SPIKES = "artifacts/systems/spikes.json"
INPUTS = {
    BUNDLE: "951098d595dfd4dabbdbab6c063a0650c491337cc3c0b3d26f5d4fd124f1fb25",
    FLAVOR: "e9b78319a14be3c462beab18dd5a8a135ce9f7d2b2dc5ecb8b2b9b22c8195593",
    PREVIOUS: "e661ebe4aecee443472f2c8fd36925a17f6527827bd202cef3b6cd61f6993fa8",
    HORIZON: "b10503c0a05453431ab4e30c0ad6b1c5b9d20293f5bce3cd4df420d4779e2f45",
    SPIKES: "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
}
OUTPUT = Path("artifacts/systems/seed_patterns.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    results = seed_patterns.audit(load(root, BUNDLE), load(root, FLAVOR))
    results["collision"] = seed_collision.audit(load(root, SPIKES), load(root, PREVIOUS),
                                               load(root, HORIZON))
    return dict(checkpoint="9648c29194f124d723fc068525240d41307b03e1", inputs_sha256_lf=INPUTS,
                status="conditional inverse constraints on seed responses",
                assumptions=["use the Standard Model as a target for a common BHSM mechanism",
                             "one orientation of saved scalar modes for exchange witnesses",
                             "electric circulation domains as a test of temporary loss of enclosure",
                             "horizon de-encapsulation is Norman's additional hypothesis"],
                results=results, physical_geometry_derived=False, physical_alpha_derived=False,
                decay_rates_derived=False, horizon_conversion_derived=False, seed_return_derived=False,
                stripping_law_derived=False, physical_prediction=False, empirical_reference=None,
                relative_error=None, FULL_BHSM_COMPLETE=False, formal_promotion=False)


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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "seed pattern record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
