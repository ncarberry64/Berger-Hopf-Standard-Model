"""Test whether the naturally excited angular beat closes without replenishment."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import cycle_beat, cycle_drag, cycle_record, cycle_shear, cycle_source
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
PREVIOUS = "artifacts/systems/self_organization.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    PREVIOUS: "196d217a6a2fae5af15d539ee0ef39e7a6d9e5ff389fe3e5b570c0d5d793d61d",
}
OUTPUT = Path("artifacts/systems/cycle_test.json")


def audit(root=ROOT):
    e, saved = (load(root, k) for k in (ELECTRON, PREVIOUS))
    results = dict(record=cycle_record.audit(saved), source=cycle_source.audit(e),
                   shear=cycle_shear.audit(e), drag=cycle_drag.audit(e, saved),
                   beat=cycle_beat.audit(e))
    return dict(checkpoint="782d841e41d4a4134ca82f61ed56f9c8d0361fc2", inputs_sha256_lf=INPUTS,
                results=results, status="conditional spectral exclusion and matched release",
                assumptions=["finite optical parent with linear flight transport",
                             "partial reflection and a single uniform layer",
                             "reflected charged pair, two angular shifts and four tensor modes",
                             "rigid initial velocities matched at contact in the new release"],
                all_recurrent_states_excluded=False, charged_attractor_derived=False,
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "cycle record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
