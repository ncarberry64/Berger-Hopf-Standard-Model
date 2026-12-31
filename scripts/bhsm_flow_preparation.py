"""Derive and test angular and pressure preparation for capture on the optical parent."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (preparation_orbits, preparation_runs, preparation_skin,
                          preparation_stress, preparation_tilt, transfer_rays)
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
RETURN = "artifacts/systems/returning_flow.json"
PRIOR = "artifacts/systems/opposing_current.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    RETURN: "229d44c107bc27959c8951789711cf2da23994c8973271824a2db9575621e648",
    PRIOR: "a7c50ad3ac0c4cfa5299379d038eaa2427b35b77d8370c9dd1b6db714dd20ca4",
}
OUTPUT = Path("artifacts/systems/flow_preparation.json")


def audit(root=ROOT):
    electron, prior, returning = (load(root, k) for k in (ELECTRON, PRIOR, RETURN))
    orbits = preparation_orbits.audit(electron, prior, returning)
    skin = preparation_skin.audit(electron)
    stress = preparation_stress.audit(electron)
    trial = preparation_runs.audit(electron, *transfer_rays.stationary(electron))
    require(prior["results"]["response"]["eps"] == trial["reflection_fraction"],
            "same contact fraction")
    return dict(checkpoint="a5d6d1ebd177fa714701a7b47c43abc85c027f54", inputs_sha256_lf=INPUTS,
                results=dict(orbits=orbits, layer=skin, pressure=stress, coupled=trial,
                             tilt=preparation_tilt.audit(orbits, returning)),
                status="conditional preparation limits and finite persistence trials",
                assumptions=["single uniform excess layer with equal rest density and tension",
                             "isotropic optical transport to first order with partial reflection",
                             "reflected n=5 pair and dynamical transverse field",
                             "two angular shifts and four tensor shapes with balanced static stress",
                             "unchanged second direction orbit means for the launch comparison"],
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "flow preparation record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
