"""Check conditional seed minima from the saved particle map and weak-current results."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import seed_minimum, seed_frames, seed_pulse, seed_orientation
from bhsm.systems.gap_metric import require

MAP = "artifacts/systems/seed_patterns.json"
WEAK = "artifacts/systems/weak.json"
INPUTS = {
    MAP: "bf3ec425953d5a97a662345d9ba3caf601b197d14af52b7b782b7a4a6bc3a249",
    WEAK: "594d5788a3564ef4e2c7eed888c8e9262f60363b889765bd9008b0f4522c0e67",
}
OUTPUT = Path("artifacts/systems/seed_minimum.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    saved = load(root, MAP)["results"]
    old = load(root, WEAK)["results"]["mixing"]
    require(old["M11_deficit"] == "0" and old["J_squared"] == "0", "aligned control")
    rows = saved["modes"]
    results = dict(labels=seed_minimum.audit(saved), orientations=seed_orientation.audit(saved),
                   aligned_control={key: old[key] for key in ("M11_deficit", "J_squared")},
                   pulse=seed_pulse.audit(rows), local=seed_frames.audit(rows))
    return dict(checkpoint="a9aab6c44d29a0a78d88c8a2c322b705b0c59d1c", inputs_sha256_lf=INPUTS,
                assumptions=["particle-line reachability, fixed gauge and scalar vertices",
                             "nonnegative Hopf weights on the four saved lines",
                             "one projected real phase generator in a fixed scalar orientation",
                             "local unitary maps on fixed Wigner columns with dense mixing",
                             "neutral slots are propagation candidates only"],
                status="conditional minima on distinct classes of response", results=results,
                physical_seed_count=None, physical_geometry_derived=False, dynamics_selected=False,
                physical_prediction=False, empirical_reference=None, relative_error=None,
                FULL_BHSM_COMPLETE=False, formal_promotion=False)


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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "seed minimum record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
