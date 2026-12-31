"""Compare forward contact time, interface area and work through the same cut."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import forward_contact
from bhsm.systems.gap_metric import require

SKIN = "artifacts/systems/connected_skin.json"
RELEASE = "artifacts/systems/release.json"
INPUTS = {
    SKIN: "b1daa321833f7c3cc91505a0e1a729b172c125646b0109538214bc85126ca663",
    RELEASE: "95c3fbe6d4bef43dd616db0ea51a9a82ef9d9665a16015233371936b2465eb64",
}
OUTPUT = Path("artifacts/systems/forward_contact.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    skin, release = load(root, SKIN), load(root, RELEASE)
    require(skin["inputs_sha256_lf"][RELEASE] == INPUTS[RELEASE], "same impact")
    return dict(checkpoint="369adbc6ce42c3dfe3bae3ee28e5fc45ad1afff8", inputs_sha256_lf=INPUTS,
                status="conditional forward contact kinematics on a connected strip",
                assumptions=["future-directed motion on the spacetime side of the skin",
                             "fixed projected cut and central skin observer in the saved coordinates",
                             "time and length in L and energy in gamma W L",
                             "two outcomes are an owner premise, no selector or probability fitted"],
                results=forward_contact.audit(skin, release["results"]),
                physical_alpha_derived=False, physical_outcome_selected=False,
                physical_prediction=False, empirical_reference=None,
                relative_error=None, FULL_BHSM_COMPLETE=False, formal_promotion=False)


def stable(data):
    if isinstance(data, dict):
        return {k: stable(v) for k, v in data.items()}
    if isinstance(data, list):
        return [stable(v) for v in data]
    if isinstance(data, float):
        return float(format(data, ".10g"))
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "forward contact record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
