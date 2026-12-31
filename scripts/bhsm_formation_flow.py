"""Formation from directional flow in the optical parent. No archived trajectories are advanced."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

import numpy as np

from bhsm.systems import formation_contact, formation_gravity, formation_magnetic, formation_selection
from bhsm.systems.gap_metric import require

BASE = "030d10682566ee2abcad0f97f042d48ec850edf5"
INPUTS = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "forward_pressure": "a4ee439fb71f01825fa10529a72276ee93334ea6876fb622ff0a21c94e279fb1",
    "particle_identity_history": "86a0ab811790b42b1093cde1f1dfb181cc75b38c4aaa5b30e9729799a6f74ff2",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"formation_flow.json"


def clean(x):
    if isinstance(x, np.ndarray):
        return clean(x.tolist())
    if isinstance(x, np.generic):
        return clean(x.item())
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return list(map(clean, x))
    return float(f"{x:.13g}") if isinstance(x, float) else x


def inputs():
    raw = {}
    for key, want in INPUTS.items():
        data = (ROOT/FOLDER/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(data).hexdigest() == want, "changed input "+key)
        raw[key] = json.loads(data)
    return raw


def encode():
    raw = inputs()
    e, prior, restart = raw["electron"], raw["forward_pressure"], raw["particle_identity_history"]
    require(prior["turns"] == restart["turns"] == 1431, "same stop")
    gravity = formation_gravity.audit(e, prior, restart)
    contact = formation_contact.audit(e, prior, restart)
    magnetic = formation_magnetic.audit(e, prior, restart)
    selection = formation_selection.audit(prior)
    readout = formation_selection.readout(e, restart, prior, contact, selection)
    results = dict(gravity=gravity, contact=contact, magnetic=magnetic, selection=selection,
                   readout=readout)
    out = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1431, additional_trips=0,
               status="conditional radiation release, projected path response and charged probe",
               assumptions=["unit optical sphere with uniform radiation at zeroth order",
                            "small degree-three intensity perturbation, no external drive",
                            "charged and material states at 1431 provide independent probes",
                            "no fit of the pressure scale or physical length"],
               results=results, physical_prediction=False, empirical_reference=None, relative_error=None,
               physical_boundary_selected=False, pressure_origin_derived=False, stability_proved=False,
               formation_proved=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat formation study")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
