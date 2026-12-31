"""Check connected-skin settling against the pinned collision and release records."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import connected_skin
from bhsm.systems.gap_metric import require

CAPTURE = "artifacts/systems/capture.json"
RELEASE = "artifacts/systems/release.json"
INPUTS = {
    CAPTURE: "b480e2a631b0d1f2e907e066d2c4bc125df6e40faea78791998b065f0e7347ef",
    RELEASE: "95c3fbe6d4bef43dd616db0ea51a9a82ef9d9665a16015233371936b2465eb64",
}
OUTPUT = Path("artifacts/systems/connected_skin.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    capture = load(root, CAPTURE)
    release = load(root, RELEASE)
    require(release["inputs_sha256_lf"][CAPTURE] == INPUTS[CAPTURE], "shared collision")
    results = connected_skin.audit(capture["results"], release["results"])
    return dict(checkpoint="e22c77dcf0011cc6b6b5ebbb98b1c7b1667701bf", inputs_sha256_lf=INPUTS,
                status="conditional local settling for the connected strip",
                assumptions=["Norman requires one continuous skin before, during and after impact",
                             "unforced infinite strip, balanced compact incident waves, no returns",
                             "length and time in L, energy in gamma W L",
                             "positive length floors are controls, no microscopic value selected"],
                results=results, free_edges_allowed=False, permanent_parent_settling_derived=False,
                seed_detachment_derived=False, physical_prediction=False, empirical_reference=None,
                relative_error=None, FULL_BHSM_COMPLETE=False, formal_promotion=False)


def stable(data):
    if isinstance(data, dict):
        return {k: stable(v) for k, v in data.items()}
    if isinstance(data, list):
        return [stable(v) for v in data]
    if isinstance(data, float):
        return 0. if abs(data) < 1.e-13 else float(format(data, ".10g"))
    return data


def encode(data):
    return (json.dumps(stable(data), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "connected skin record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
