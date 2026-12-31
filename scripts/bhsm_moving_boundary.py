"""Test redirection by a moving face and return of the signed differential."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (boundary_drag, boundary_echo, boundary_faces,
                          boundary_launch, boundary_recovery, transfer_rays)
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
TRANSFER = "artifacts/systems/pattern_transfer.json"
INDUCTION = "artifacts/systems/seed_induction.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    TRANSFER: "fd2a00dbf1d86a672dcc834a03cb743b18e995cfc4cf7b4663a090e260127a2e",
    INDUCTION: "47857fc52ec6c96c0acf324a356779bd8e6253bd2e9d80bb1233faa4d2417b0e",
}
OUTPUT = Path("artifacts/systems/moving_boundary.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    previous = load(root, TRANSFER)["results"]
    eta = load(root, INDUCTION)["results"]["forward"]["eta"]
    flux, gamma = transfer_rays.stationary(load(root, ELECTRON))
    require(abs(gamma-previous["rays"]["gamma"]) < 1.e-11, "unchanged response units")
    faces = boundary_faces.audit(flux, previous["band"]["interval"])
    drag = boundary_drag.audit(flux, gamma)
    omega = boundary_drag.terminal(flux, gamma)
    response = boundary_recovery.audit(flux, gamma, omega, eta)
    launch = boundary_launch.audit(flux, gamma, omega, drag["slope"])
    echo = boundary_echo.audit(flux, gamma)
    require(abs(response["orders"][0]["exponential"][1]["equilibrium"]-launch["moving"]) < 1.e-10,
            "matching startup and equilibrium")
    require(abs(drag["torque_at_rest"]-echo["first_torque"]) < 1.e-9, "same incident torque")
    results = dict(faces=faces, drag=drag, response=response, launch=launch, echo=echo)
    return dict(checkpoint="8ecbcaae13eb784bbe76479210aab86e4216a389", inputs_sha256_lf=INPUTS,
                assumptions=["weak specular fraction at one rotating meridian",
                             "stationary reference intensity and fresh incident paths for the open test",
                             "support carries the reaction with no additional projected source",
                             "linear odd angular and strain sector with the charged and scalar sectors fixed",
                             "independent path residence and unperturbed injection",
                             "closed lossless control treated separately"],
                results=results, status="conditional open recovery of a signed current difference",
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "moving boundary record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
