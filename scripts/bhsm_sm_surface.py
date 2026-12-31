"""Forward structural tests and comparison with the charged surface at trip 1152."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (sm_surface_arc, sm_surface_face, sm_surface_flux, sm_surface_labels,
                          sm_surface_moment, sm_surface_response, sm_surface_shape)
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "artifacts/systems/equilibrium_history.json": "3d4c836461c6fb92b9d8b88d97727284fc898c490939457f6c4de439ad99e62e",
    "artifacts/systems/seed_patterns.json": "bf3ec425953d5a97a662345d9ba3caf601b197d14af52b7b782b7a4a6bc3a249",
}
OUTPUT = Path("artifacts/systems/sm_surface.json")


def audit(root=ROOT):
    def load(name):
        path = "artifacts/systems/"+name+".json"
        raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == INPUTS[path], "changed input "+path)
        return json.loads(raw)
    e, history = load("electron"), load("equilibrium_history")
    results = dict(labels=sm_surface_labels.audit(load("seed_patterns")),
                   flux=sm_surface_flux.audit(e, history), arc=sm_surface_arc.audit(e, history),
                   face=sm_surface_face.audit(e, history), shape=sm_surface_shape.audit(),
                   response=sm_surface_response.audit(), moment=sm_surface_moment.audit())
    return dict(checkpoint="d05e86e950404675accced692385da50743b1f23", inputs_sha256_lf=INPUTS,
                results=results, status="conditional forward tests and independent external comparisons",
                assumptions=["the particle is seed plus local spacetime plus hypersphere dynamics",
                             "Standard Model observables are targets for emergence",
                             "all numerical premises and controls are branch specific"],
                physical_prediction=False, empirical_reference=None, relative_error=None,
                physical_pressure_selected=False, encapsulation_proved=False, sm_derived=False,
                formal_promotion=False, FULL_BHSM_COMPLETE=False)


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
        require(raw == encode(audit()), "repeat joint tests")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "joint tests")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
