"""Test how geometry organizes incident flow without a selected final pattern."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import organize_cost, organize_flow, organize_gap, organize_saved
from bhsm.systems.gap_metric import require

ELECTRON = "artifacts/systems/electron.json"
SPIKES = "artifacts/systems/spikes.json"
OPPOSING = "artifacts/systems/opposing_current.json"
PREPARATION = "artifacts/systems/flow_preparation.json"
INPUTS = {
    ELECTRON: "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    SPIKES: "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    OPPOSING: "a7c50ad3ac0c4cfa5299379d038eaa2427b35b77d8370c9dd1b6db714dd20ca4",
    PREPARATION: "8346a69bb69a6de5beb13349b1df02fdeb82b50d2a042ba359c0a4113e8b4374",
}
OUTPUT = Path("artifacts/systems/self_organization.json")


def audit(root=ROOT):
    e, spikes, opp, prep = (load(root, k) for k in (ELECTRON, SPIKES, OPPOSING, PREPARATION))
    results = dict(saved=organize_saved.audit(opp, prep), gap=organize_gap.audit(spikes),
                   energy=organize_cost.audit(e), flow=organize_flow.audit(e))
    return dict(checkpoint="e8434b92642fd4215dcac348f01b9db08d472dff", inputs_sha256_lf=INPUTS,
                results=results, status="conditional response proofs and mobile release checks",
                assumptions=["separate open strip and finite returning optical parent",
                             "fixed gap cuts for the open wave theorem",
                             "uniform excess layer and partial reflection on one meridian",
                             "linear optical transport, two angular fields and four tensor shapes",
                             "reflected pair, specified winding and locally neutral initial overlap"],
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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "self-organization record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
