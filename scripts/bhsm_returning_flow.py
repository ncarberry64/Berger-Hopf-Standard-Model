"""Follow outgoing disturbances and the signed response on a finite optical parent."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import recirc_flight, recirc_loop, recirc_mean, recirc_static, transfer_rays
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
BOUNDARY = "artifacts/systems/moving_boundary.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    BOUNDARY: "6628b4d958361d5e2eb9440d516c821efd54069fb1a7bc51335576bd63255bc2",
}
OUTPUT = Path("artifacts/systems/returning_flow.json")


def audit(root=ROOT):
    prior = load(root, BOUNDARY)
    previous = prior["results"]
    induction = "artifacts/systems/seed_induction.json"
    raw = (root/induction).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == prior["inputs_sha256_lf"][induction], "pressure input")
    eta = json.loads(raw)["results"]["forward"]["eta"]
    flux, gamma = transfer_rays.stationary(load(root, ELECTRON))
    omega = previous["drag"]["omega"]
    flight = recirc_flight.audit(flux, gamma, omega)
    static = recirc_static.audit(flux, gamma)
    mean = recirc_mean.audit(flux, gamma, omega)
    closed = recirc_loop.audit(flux, gamma, eta)
    require(abs(static["free_linear"]["ray_inertia"]-2*mean["initial"]["absolute_j_psi"]) < 1.e-7,
            "initial sky symmetry")
    require(abs(closed["ray_momentum"]+closed["support_momentum"]-mean["initial"]["j_phi"]) < 1.e-8,
            "same angular budget")
    return dict(checkpoint="313a4c25a94e07ddc9f75b478d1cac0ff6ef6ef0", inputs_sha256_lf=INPUTS,
                results=dict(flight=flight, static=static, mean=mean, closed=closed),
                status="conditional return of the projected current difference",
                assumptions=["single regular meridian with incoherent partial reflection",
                             "prescribed rotation for exact first flight and time mean",
                             "linear free support and angular feedback about an isotropic sky",
                             "opposing nonrigid source held fixed in the recovery comparison"],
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "returning flow record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
