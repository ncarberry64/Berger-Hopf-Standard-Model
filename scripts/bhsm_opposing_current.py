"""Test the origin, feedback and persistence of the opposing angular current."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import opposing_motion, opposing_origin, opposing_sign, transfer_rays
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
RETURN = "artifacts/systems/returning_flow.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    RETURN: "229d44c107bc27959c8951789711cf2da23994c8973271824a2db9575621e648",
}
OUTPUT = Path("artifacts/systems/opposing_current.json")


def audit(root=ROOT):
    electron = load(root, ELECTRON)
    baseline = load(root, RETURN)["results"]["closed"]
    origin = opposing_origin.audit(electron)
    require(abs(origin["contributions"]["total"]["differential"]-baseline["signal"]) < 1.e-12,
            "recover the opposing source from its physical terms")
    sign = opposing_sign.audit(electron)
    response = opposing_motion.audit(electron, *transfer_rays.stationary(electron))
    require(response["eps"] == baseline["fraction"], "same fraction")
    return dict(checkpoint="382e7f8e4cd9afb2b850cc3fe92875aa12668328", inputs_sha256_lf=INPUTS,
                results=dict(origin=origin, sign=sign, response=response),
                status="conditional two-plane return and charged response",
                assumptions=["reflected charged pair in the n=5 optical sector",
                             "instantaneous Gauss constraint and dynamical transverse field",
                             "normalized charged Hamiltonian with linear angular transport",
                             "single partially reflecting meridian and fixed material inertia",
                             "separate preparations of the preserved orbit means"],
                physical_flow_derived=False, physical_seed_geometry_derived=False,
                correction_selected=False, empirical_reference=None, relative_error=None,
                physical_prediction=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "opposing current record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
