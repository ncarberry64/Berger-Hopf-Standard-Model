"""Reproduce the conditional spatial field, matter, enclosure and gravity study."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bhsm.systems import (axis_gravity, coupled, hopf_radiation, parent_enclosure,
                          parent_launch, retarded_caps, round_stress)
from bhsm.systems.phase_bounds import check

OUTPUT = Path("artifacts/systems/coupled.json")
BASE = "artifacts/systems/"
PHOTON = "artifacts/action_extension/BHSM_AE3_C2_PHOTON_SYMBOL_AUDIT.json"
PINNED = {
    BASE+"baseline.json": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
    BASE+"state_response.json": "39ef60cd030a01fd0b13f1763b8a6b3ba16f39a1343e15354125da03a56b4759",
    BASE+"slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    PHOTON: "8fa26d82cf2a672bcb2e89e8dd9d6c4f81f5394a0a01831b47f473dcda743cc8",
}


def compare(local, parent):
    intrinsic = local["branches"]["empty"]
    caps = parent["responding"]
    start, final = caps["wall_right_limit"], caps["final"]
    check(local["duration"] == parent["duration"] and
          all(abs(Q(intrinsic["initial"][k])-Q(caps["initial"][k])) < Q("1e-15")
              for k in ("A", "C", "h", "k", "energy", "electric_current")),
          "common initial state or clock mismatch")
    wt, _, yt = round_stress.neutral_trace()
    # Relative force (1,3). Project the response on the common (1,1) direction.
    fraction = 16/((wt+yt)*(1/wt+9/yt))
    check(fraction == Q(15, 16) and
          abs(Q(start["normal_power_Q"])/Q(start["power"])-fraction) < Q("1e-15"),
          "projected first power")
    check(Q(intrinsic["initial"]["E_Q"]) == 0 < Q(start["E_Q"]) and
          Q(intrinsic["final"]["log_shape"]) < 0 and Q(final["log_shape"]) < 0,
          "onset and shear comparison")
    return {
        "same_matter_at_formation": True, "same_initial_geometry": True,
        "empty_local_potential_first_power": 2, "retarded_parent_potential_first_power": 1,
        "empty_local_shape_first_power": 4, "retarded_parent_shape_first_power": 3,
        "common_direction_fraction_of_initial_parent_power": str(fraction),
        "orthogonal_fraction": str(1-fraction),
        "requires_common_incidence_and_no_incoming_wave": True,
        "smooth_unsourced_junction_compatible_with_this_source": False,
        "two_regimes_additive": False, "photon_normalization_derived": False,
    }


def audit(root):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        check(sha256(raw).hexdigest() == PINNED[name], "changed checkpoint input "+name)
        return json.loads(raw)

    baseline, state, path, photon = map(source, PINNED)
    check(state["action"] == baseline["results"]["action"] == "BHSM-AE-4.0.0"
          and state["baseline"] == baseline["milestone"] == "bhsm-systems-2026-12-15"
          and state["checkpoint"] == path["checkpoint"]
          and not state["physical_prediction"] and not state["common_physical_state_selected"]
          and all(state["inputs_sha256_lf"][k] == PINNED[k]
                  for k in (BASE+"baseline.json", BASE+"slice_path.json")), "scope mismatch")
    family = baseline["results"]["family"]["kernel"]
    local = coupled.audit(path, family, state)
    parent = retarded_caps.audit(path, family)
    return {
        "checkpoint": "aad0a86ea9aea0312d1a509c64bd91ea905f9a9f", "baseline": state["baseline"],
        "reference_action": state["action"], "inputs_sha256_lf": PINNED,
        "scope": "conditional short interval with a responding background and projected gravity",
        "formation": state["formation"], "physical_prediction": False,
        "physical_parent_solution": False, "empirical_reference": None, "relative_error": None,
        "results": {
            "comparison": compare(local, parent), "parent": parent, "local": local,
            "radiation": hopf_radiation.audit(), "enclosures": parent_enclosure.audit(),
            "gravity": axis_gravity.audit(), "stress": round_stress.audit(photon),
            "junction": parent_launch.audit(),
        },
        "open": [
            "physical formation, common field incidence and the metric and gauge junction laws",
            "parent metric, fiber, material and stress equations beyond the two projected lengths",
            "localized material boundary and angularly resolved gravitational feedback",
            "normalization, radiative dressing, absolute clock and calibration",
        ],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the coupled study record")
    group.add_argument("--json", action="store_true")
    group.add_argument("--section", help="print a single result")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible coupled response")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Coupled record differs. Inspect assumptions and inputs.")
        else:
            print("Verified", OUTPUT.as_posix())
    elif args.section is not None:
        if args.section not in report["results"]:
            parser.error("choose from " + ", ".join(report["results"]))
        print(encode(report["results"][args.section]), end="")
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_COUPLED.md or select --section", ", ".join(report["results"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
