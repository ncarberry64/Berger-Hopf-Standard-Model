"""Test the fine-structure contact, geometric envelopment and reciprocal release."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (capture_collision, capture_contact, capture_envelope,
                          capture_phase,
                          capture_response, capture_transition)
from bhsm.systems.circulation_moving import Linked
from bhsm.systems.gap_metric import require

INTERFACE = "artifacts/action_extension/BHSM_COVARIANT_BUBBLE_INTERFACE_MECHANICS.json"
INPUTS = {
    INTERFACE: "9c4b4762a8945462132f7aaff425020b5092c62b3b5fcdaa10d6541890d3d07a",
    "artifacts/systems/directional_flow.json": "80ca01a92035e86ec256f2cb00e5873e839d8763516140cafa6f54d40293a518",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/loop_charge.json": "95f954027a4db42f5ac93d74a67fdbd3f4f5779d11bb1db127ef264c828d9d24",
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660"
}
OUTPUT = Path("artifacts/systems/capture.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    history, mixed, loop, circ, electron = [load(root, k)["results"] for k in INPUTS if k != INTERFACE]
    old = circ["moving"]["selected"]
    energy = loop["releases"]["trials"]["equal_energy"]["energy"]
    require(old["angular_numbers"] == [5, -5] and energy == old["pair_energy"], "pair inputs")
    require(not mixed["conventions"]["fine_structure"]["physical_kinetic_coefficient_selected"],
            "optical normalization only")
    push = history["cases"]["push"]
    require(not history["physical_capture_derived"] and history["optical_cycles"] == 8,
            "interpretation of previous history")
    source = {"results": electron}
    a = Linked(source, old["power"], order=12, grid=144)
    results = dict(collision=capture_collision.audit(load(root, INTERFACE)),
                   contact=capture_contact.audit(a, old),
                   phase=capture_phase.audit(a, old),
                   envelope=capture_envelope.audit(a, circ["streams"]),
                   precursor=capture_transition.precursor(source, energy),
                   transition=capture_transition.audit(a, old),
                   response=capture_response.audit(a),
                   reused=dict(charge_range=push["charge_range"], weight_range=push["weight_range"],
                               cycles=8, fourfold_growth=history["original_angular_growth"]))
    return dict(checkpoint="98b9e2c43f6fbeb12cfd73abd71931ac8300d626", inputs_sha256_lf=INPUTS,
                status="conditional optical contact and conversion tests",
                assumptions=["symbolic area coefficient on regular interface, independent of optical units",
                             "adopted charge and optical kinetic coefficient, unit reference sphere",
                             "the two orientation families are free trial states with static Maxwell fields",
                             "closed ray links describe reference paths, no selected microscopic rim",
                             "prescribed conserved currents for the Maxwell work histories",
                             "fixed occupied reference and one pair channel for the transition tests",
                             "separate linear neutral parent projection with one matching scalar profile"],
                results=results, physical_alpha_derived=False, physical_capture_derived=False,
                physical_annihilation_derived=False, physical_prediction=False, empirical_reference=None,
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "capture record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
