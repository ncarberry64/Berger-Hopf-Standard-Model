"""Check the collision continuations, electromagnetic return and required source."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (release_front, release_packet, release_propagation,
                          release_radiation, release_source, release_symmetric)
from bhsm.systems.gap_metric import require

INTERFACE = "artifacts/action_extension/BHSM_COVARIANT_BUBBLE_INTERFACE_MECHANICS.json"
INPUTS = {
    INTERFACE: "9c4b4762a8945462132f7aaff425020b5092c62b3b5fcdaa10d6541890d3d07a",
    "artifacts/systems/capture.json": "b480e2a631b0d1f2e907e066d2c4bc125df6e40faea78791998b065f0e7347ef",
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660"
}
OUTPUT = Path("artifacts/systems/release.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    files = {name: load(root, name) for name in INPUTS}
    previous = files["artifacts/systems/capture.json"]
    require(previous["inputs_sha256_lf"][INTERFACE] == INPUTS[INTERFACE], "same tension law")
    capture = previous["results"]
    old = files["artifacts/systems/circulation.json"]["results"]["moving"]["selected"]
    require(old["power"] == 5 and old["angular_numbers"] == [5, -5], "linked pair")
    energy = old["pair_energy"]
    front = release_front.audit(capture["collision"])
    lam, ledger = release_source.old_ledger(files["artifacts/systems/electron.json"], old, capture)
    packet = release_packet.audit(energy, lam)
    choice = packet["chosen"]
    results = dict(front=front, strip_band=release_radiation.audit(front), optical_lambda=lam,
                   ledger=ledger, packet=packet, propagation=release_propagation.audit(choice, energy, lam),
                   source=release_source.audit(ledger, choice, energy, lam),
                   symmetric=release_symmetric.audit(energy, lam, capture["transition"]["stationary"]))
    return dict(checkpoint="0cb17d5fdd22b461f271c52256357b128d2a100c", inputs_sha256_lf=INPUTS,
                status="conditional continuations, inverse Maxwell data and source restrictions",
                assumptions=["unforced strip with symbolic area coefficient and two possible domains",
                             "bounded transverse strip current and no incoming radiation for the band test",
                             "fixed unit optical slice with the saved charge and kinetic normalization",
                             "full neutral return, no recoil or remnants for the inverse optical target",
                             "prescribed sources, optical comparisons independent of the strip units"],
                results=results, physical_seed_break_derived=False, transfer_law_selected=False,
                physical_annihilation_derived=False, physical_prediction=False, empirical_reference=None,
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "release record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
