"""Test geometry, pressure and three responses without advancing the saved histories."""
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

from bhsm.systems import forward_atom, forward_spectra, forward_transfer, forward_tube
from bhsm.systems.gap_metric import require

BASE = "a61eac076f58d73fb75f423e0fdf2ede0482b72f"
INPUTS = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "circulation": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "particle_identity": "9849428055d654c08a408cb6d31ae4ede01166b4e2e91cd4b562eacecf337610",
    "particle_identity_history": "86a0ab811790b42b1093cde1f1dfb181cc75b38c4aaa5b30e9729799a6f74ff2",
}
FOLDER = Path("artifacts/systems")
OUTPUT = FOLDER/"forward_pressure.json"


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
    e, old = raw["electron"], raw["circulation"]
    identity, restart = raw["particle_identity"], raw["particle_identity_history"]
    require(identity["checkpoint"] == restart["checkpoint"] and
            identity["turns"] == restart["turns"] == 1431, "same saved stop")
    out = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1431, additional_trips=0,
               status="conditional response tests, no empirical parameter selection",
               assumptions=["positive-tension skin and specular optical paths in the pressure controls",
                            "timelike forward evolution alone supplies no stress normalization",
                            "matched angular probe on a reference slice and separate gravity comparison",
                            "no identification of a physical atomic or electron enclosure"],
               results=dict(tube=forward_tube.audit(e, old, identity),
                            atom=forward_atom.audit(e, identity, restart),
                            transfer=forward_transfer.audit(e, identity, restart),
                            spectra=forward_spectra.audit(e, restart)),
               physical_prediction=False, empirical_reference=None, relative_error=None,
               physical_boundary_selected=False, pressure_origin_derived=False, stability_proved=False,
               atomic_radius_derived=False, formal_promotion=False, FULL_BHSM_COMPLETE=False)
    return {OUTPUT: (json.dumps(clean(out), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = encode()
    if args.write:
        require(outputs == encode(), "repeat pressure study")
        for path, blob in outputs.items():
            (ROOT/path).write_bytes(blob)
    for path, blob in outputs.items():
        require(blob == (ROOT/path).read_bytes().replace(b"\r\n", b"\n"), "check "+str(path))
        print("Verified", path.as_posix())


if __name__ == "__main__":
    main()
