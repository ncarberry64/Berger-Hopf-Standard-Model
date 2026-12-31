"""Check the joint passage of the seed and spacetime without assuming a return."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import carried_support, gap_retention
from bhsm.systems.gap_metric import require

PULSE = "artifacts/systems/support_pulse.json"
HYBRID = "artifacts/BHSM_aether_full_sobolev_hybrid_actualization_v15_57.json"
SPIKES = "artifacts/systems/spikes.json"
INPUTS = {
    SPIKES: "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    PULSE: "dbc4604d89a9c77aabe336f7e428040d49a026c6f53e0af8d5ee1a0c10f69605",
    HYBRID: "37e7894ca7383f95ef14c874f47314ef1f66b9104431af79ca21246c372db34a",
}
OUTPUT = Path("artifacts/systems/carried_support.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    results = carried_support.audit(load(root, PULSE), load(root, HYBRID))
    results["gap"] = gap_retention.audit(load(root, SPIKES)["results"])
    return dict(checkpoint="26392fc95e3e1ad284ddbe3fc6423d4b928d97b4", inputs_sha256_lf=INPUTS,
                status="conditional co-transport and loss of return checks",
                assumptions=["the geometry carries the spacetime it envelops at that moment",
                             "resolved histories of one seed, no closing arrival assumed",
                             "tag overlap across observations is an optional history check",
                             "old reset applies only on its specified event class"],
                results=results, physical_envelope_derived=False, seed_return_derived=False, stripping_law_derived=False,
                physical_alpha_derived=False, physical_prediction=False, empirical_reference=None,
                relative_error=None, FULL_BHSM_COMPLETE=False, formal_promotion=False)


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
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "carried support record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
