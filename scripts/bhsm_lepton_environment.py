"""Compare electron and muon response on the retained environmental branches."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import lepton_dilation, lepton_opening, lepton_optical, lepton_pressure
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "artifacts/systems/sm_surface.json": "18bb64db8e1f5052f9c8c495834c5761bcb83aa6923b79afb06ad9acff1ed7cd",
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/weak.json": "594d5788a3564ef4e2c7eed888c8e9262f60363b889765bd9008b0f4522c0e67",
    "artifacts/systems/knot_response.json": "84da4015913edc6806d16cb0d03538b51c55c2220c9730c5349aa5c62da185a6",
    "artifacts/systems/operation_muon_family_pauli_20261215.json": "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d"
}
OUTPUT = Path("artifacts/systems/lepton_environment.json")


def audit(root=ROOT):
    def load(name):
        path = "artifacts/systems/"+name+".json"
        raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == INPUTS[path], "changed input "+path)
        return json.loads(raw)
    electron, muon = load("electron"), load("operation_muon_family_pauli_20261215")
    optical = lepton_optical.audit(electron, load("circulation"), muon)
    dilation = lepton_dilation.audit(electron, muon)
    opening = lepton_opening.audit(load("weak"), muon)
    pressure = lepton_pressure.audit(electron, load("sm_surface"), muon, load("knot_response"))
    results = dict(optical=optical, dilation=dilation, opening=opening, pressure=pressure)
    return dict(checkpoint="bd1d03a07da391ceb78a54c76a4995270774e83a", inputs_sha256_lf=INPUTS,
                results=results, status="conditional common law and separate observable tests",
                assumptions=["retained family weights with historical charge anchor",
                             "common electromagnetic normalization within each comparison",
                             "each response uses its stated boundary and state assumptions"],
                empirical_reference="Operation Muon post-comparison only in pressure.comparison",
                relative_error=None, physical_prediction=False, encapsulation_proved=False,
                physical_muon_lifetime=None, physical_anomaly=None, sm_derived=False,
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
        require(raw == encode(audit()), "repeat lepton environment")
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "lepton environment")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
