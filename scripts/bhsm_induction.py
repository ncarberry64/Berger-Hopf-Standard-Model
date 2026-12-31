"""Matched launch response to a prescribed parent motion. See docs/BHSM_INDUCTION.md."""
import argparse
from hashlib import sha256
import json
from math import hypot, pi
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems.gap_metric import fmt, require
from bhsm.systems.parent_antipode import launch
from bhsm.systems.parent_dipole import scales

PARENT = "artifacts/systems/parent_response.json"
OUTPUT = "artifacts/systems/induction.json"
DIGEST = "0255ff8083407ea1a2bbe74e13ee8bf212ef42b0cc6ffc210d6b7a76e1c7b29e"


def pinned(root, name, digest):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == digest, "changed input "+name)
    return json.loads(raw)


def coefficients(mu):
    """Dimensionless coefficients per unit fractional radius amplitude."""
    require(mu > 0, "positive mass scale")
    S, b, omega = scales(mu)
    # Evaluate 1-omega^2 without subtracting two nearly equal numbers.
    levels = [(k, hypot(k, mu)) for k in (1.5, 2.5)]
    gap = mu**2*sum(1/(E+k) for k, E in levels)
    intrinsic = b*pi**2/12*gap*(S+4)/S**2
    clock = b*pi**2*omega**2/3
    electric = launch(mu)["electric_cost"]
    pressure = 2*sum(k*k/E for k, E in levels)+electric
    return {
        "charge_moment_at_launch": b,
        "common_initial_second_derivative": -omega**2*b,
        "charge_fourth_order_equal_conformal_time": intrinsic,
        "charge_fourth_order_clock_conversion": clock,
        "charge_fourth_order_equal_proper_time": intrinsic+clock,
        "launch_R_pressure_trace": pressure,
        "R0_energy_second_order_either_clock": -pi**2*pressure,
    }


def audit(root):
    parent = pinned(root, PARENT, DIGEST)
    name = "artifacts/systems/finite_surface.json"
    finite = pinned(root, name, parent["inputs_sha256_lf"][name])
    mu = finite["results"]["screened"]["mu0"]
    state = parent["results"]["antipodal"]
    require(state["phase_on_both_deficits"] == "pi" and state["net_electric_charge"] == 0
            and state["launch_momentum_density_zero"], "same opposite-side launch")
    data = coefficients(float(mu))
    require(fmt(launch(float(mu))["electric_cost"]) == state["R_electric_energy_at_launch"],
            "one common Gauss field")
    require(0 < data["charge_fourth_order_equal_conformal_time"]
            < data["charge_fourth_order_equal_proper_time"]
            and data["R0_energy_second_order_either_clock"] < 0, "launch signs")
    return {
        "checkpoint": "49230972cbde03ef380b71811e961f1a4d6a35ec",
        "inputs_sha256_lf": {PARENT: DIGEST, name: parent["inputs_sha256_lf"][name]},
        "scope": "Local Taylor coefficients for a prescribed round motion minus a static control",
        "mu0": mu, "radius_ratio": "1 + epsilon sin^2(pi tau)",
        "assumptions": ["fixed physical mass", "common comoving coordinates and initial states",
                        "same conformal Maxwell normalization, zero initial transverse data",
                        "smooth evolution from a turning slice"],
        "coefficients": {k: fmt(v) for k, v in data.items()},
        "difference_coefficients_per_unit_epsilon": True,
        "change_of_total_signed_charge": 0, "change_of_total_rotation_charges": [0]*6,
        "sustained_induction_established": False, "inertia_derived": False,
        "electron_spin_derived": False, "parent_solved": False,
        "formal_promotion": False, "physical_prediction": False,
    }


def payload(root):
    return (json.dumps(audit(root), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = payload(ROOT)
    if args.check or args.write:
        require(data == payload(ROOT), "nonrepeatable induction results")
        if args.write:
            (ROOT/OUTPUT).write_bytes(data)
        require((ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n") == data, "changed results")
        print("Verified", OUTPUT)
    else:
        print(data.decode(), end="")
