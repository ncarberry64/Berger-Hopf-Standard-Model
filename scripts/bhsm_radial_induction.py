"""Test continuous induction from the same stationary optical parent."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[var] = "1"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import radial_transfer
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/loop_charge.json": "95f954027a4db42f5ac93d74a67fdbd3f4f5779d11bb1db127ef264c828d9d24",
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/selection.json": "a5f712ae4f3e82ed9d7f79d587a454b6d08af5f4cc824ccc4f0dbf3678372931",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660"
}
OUTPUT = Path("artifacts/systems/radial_induction.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    loop, circulation, selection, electron = [load(root, k) for k in INPUTS]
    launch = loop["results"]["releases"]["trials"]["equal_energy"]
    moving = circulation["results"]["moving"]["selected"]
    require(launch["energy"] == moving["pair_energy"] and moving["power"] == 5,
            "unchanged initial pattern")
    results = radial_transfer.audit(electron, launch["energy"], moving["contrast"],
                                     circulation["results"]["streams"]["signed_distribution_ceiling"])
    results["saved_fixed_maximum_free_overlap"] = launch["maximum_free_overlap"]
    results["saved_angular_growth"] = selection["results"]["coupled"]["selected"]["growth_rate"]
    return dict(checkpoint="7bf97d72664d9ae91758c7bdc77ce070b45b79a8",
                inputs_sha256_lf=INPUTS, results=results,
                assumptions=["inferred optical parent rays, same continuous distribution and gravity constants",
                             "two charged columns on the unit optical chart with the saved initial phase",
                             "fixed mean scale, lowest even nonconstant profile in the reciprocal evolution",
                             "quadratic metric and ray action, linear coupling to the nonlinear charged system",
                             "three controls supply explicit incoming ray data, no adjustment during evolution"],
                open=["local Einstein constraints beyond the projection", "origin and phase of incoming disturbances",
                      "relaxation into the circulating state", "physical charge and electron identification"],
                physical_prediction=False, formal_promotion=False, empirical_reference=None,
                relative_error=None, FULL_BHSM_COMPLETE=False)


def encode(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = encode(audit())
    if args.write:
        require(raw == encode(audit()), "repeat induction history")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "radial induction record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
