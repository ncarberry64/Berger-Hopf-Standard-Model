"""Charge, pressure and winding under one parent response after 83ff6173."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (closure_motion, closure_pressure, closure_reset,
                          closure_response, closure_source)
from bhsm.systems.gap_metric import require

BASE = Path("artifacts/systems")
OUTPUT = BASE/"closure.json"
SAVED = "45d581d51754b93153deb6bf401b3317ecd4b60c45bd93bccf164d0233e12636"


def inputs(root):
    digests = {}

    def read(key, digest):
        rel = BASE/(key+".json")
        raw = (root/rel).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == digest, "changed input "+key)
        digests[rel.as_posix()] = digest
        return json.loads(raw)

    saved = read("redistribution", SAVED)
    earlier = [read(k, saved["inputs_sha256_lf"][(BASE/(k+".json")).as_posix()])
               for k in ("cycle", "recovery", "restoration", "induction", "parent_response", "finite_surface")]
    return (saved, *earlier), digests


def compare(response, reset, motion):
    """Intersect sufficient protection, inverse return and projected geometry."""
    limits = reset["pulse_only"]
    require(limits["single_rise_and_fall"]
            and Q(response["reciprocal_integral_at_most"]) <= Q(limits["inverse_area_at_most"])
            and Q(response["peak_times_reciprocal_integral_at_most"]) <= Q(limits["peak_times_inverse_area_at_most"])
            and response["time_closed"] == reset["time_closed"]
            and response["abs_s_at_most"] == reset["abs_s_at_most"] == motion["abs_s_at_most"]
            and Q(response["integrated_non_photon_free_leg_rms_forcing_below"])
            < Q(reset["nonphoton_allowance_for_energy_and_current"]), "same inverse hypotheses")
    targets = reset["targets"]
    necessary = Q(targets["dipole"]["single_pulse_peak_total_RMS_current_above"])
    free = Q("3.47")
    require(necessary > free and response["polarization_charge_and_current_return"]
            and not response["field_return"] and response["relative_degree_throughout"] == -1,
            "return of bound charge is distinct from return of the free dipole")
    folded = motion["depth_constant_angular_potential"]["evolution"]
    require(Q(folded["electric_weight_closed"][1]) < response["peak_at_least_in_this_sufficient_class"]
            and Q(folded["signed_dipole_at_one_below"]) < Q(".999999")
            and Q(folded["current_moment_at_one_below"]) < 0, "projected field response")
    return {
        "ordinary_current_RMS_below_in_sufficient_history": str(free),
        "dipole_reset_requires_peak_total_RMS_current_above_on_same_history": str(necessary),
        "polarization_current_is_additional_free_charge": False,
        "projected_cap_enters_sufficient_history": False,
        "sufficient_history_is_required_for_winding": False,
        "full_recovery_in_any_tested_reduction": False,
    }


def audit(root):
    items, hashes = inputs(root)
    source = closure_source.audit(*items)
    pressure = closure_pressure.audit(*items)
    motion = closure_motion.audit(*items)
    response = closure_response.audit(*items)
    reset = closure_reset.audit(*items)
    combined = compare(response, reset, motion)
    require(not source["additional_free_material_current_in_tested_sector"]
            and not pressure["launch"]["electrostatic_tip_force_balanced_by_smooth_join"]
            and not source["common_parent_electric_reversal_compatible"],
            "current and pressure from the retained sector")
    return {
        "checkpoint": "83ff6173e421091036238774ecfcd81ea7fedd00",
        "inputs_sha256_lf": hashes, "reference_action": items[0]["reference_action"],
        "scope": "separate conditional cap, moving projection and intrinsic response tests",
        "results": {"source": source, "pressure": pressure, "motion": motion,
                    "response": response, "reset": reset, "joint": combined},
        "open": ["local charged normal state with consistent longitudinal and transverse variations",
                 "moving depth modes, their material reaction and both endpoint stresses",
                 "endogenous field coefficients or additional action-derived charged degrees of freedom",
                 "winding and return relative to the moving reference with all charge and work accounted for"],
        "physical_electron_derived": False, "parent_solved": False, "formal_promotion": False,
        "physical_prediction": False, "full_recovery_with_preserved_winding": False,
    }


def encode(root):
    return (json.dumps(audit(root), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    payload = encode(ROOT)
    if args.check or args.write:
        require(encode(ROOT) == payload, "nonrepeatable closure record")
        if args.write:
            (ROOT/OUTPUT).write_bytes(payload)
        require((ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n") == payload, "closure record differs")
        print("Verified", OUTPUT.as_posix())
    else:
        print(payload.decode(), end="")
