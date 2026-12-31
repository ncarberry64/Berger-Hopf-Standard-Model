"""Reproduce the spike, gap, local traction and charged return comparisons."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import spike_contact, spike_flow, spike_knot, spike_period, spike_skin
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/local_geometry.json": "4b20b3f3355902ad085a61644065a6b4a20f6ac7e36ab7f8e88008349dcb0843",
    "artifacts/systems/redistribution.json": "45d581d51754b93153deb6bf401b3317ecd4b60c45bd93bccf164d0233e12636",
    "artifacts/systems/closure.json": "2992661884cf341319680ce17657ae9a0f73cf45e4b14ec48ac44c3ba40a1e4d",
}
OUTPUT = Path("artifacts/systems/spikes.json")
SECTIONS = ("flow", "period", "skin", "knot", "contact", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed spike input "+name)
    return json.loads(raw)


def joint(local, closure, results):
    prior = closure["results"]["response"]
    require(all(not part["physical_prediction"] for part in results.values()),
            "review comparison scope")
    require(prior["relative_degree_throughout"] == -1 and not prior["field_return"]
            and not prior["pressure_closed"] and not prior["coefficient_equation_derived"]
            and not closure["results"]["joint"]["sufficient_history_is_required_for_winding"],
            "distinct winding control")
    require(len({r["through"] for r in local["planar"] if r["net_inlet"] == 0}) == 3,
            "previous route ambiguity")
    row = results["flow"]["by_gap"]["quarter"]
    require(results["flow"]["translation"]["curvature"] > 0
            and not results["skin"]["tip_intensity_is_uniform_normal_pressure"]
            and not results["period"]["simultaneous_cancellation_possible"]
            and not results["knot"]["one_locally_potential_route_sufficient"]
            and not results["contact"]["regular_shift_alone_sufficient_on_closed_cut"],
            "review feedback conclusions")
    return {
        "same_planar_cut": {"through_share_without_period": row["through_share"],
                            "around_share_without_period": row["around"]/2,
                            "positive_fixed_length_centering_cost": True,
                            "gap_width_freely_stabilized": False,
                            "contact_shape_selected": False},
        "return_with_field_and_winding": {
            "scalar_path_current_matches": False, "regular_shift_alone_matches": False,
            "direct_transfer_requires_local_twist": True,
            "extra_causal_carrier_charge_mean_above":
                results["contact"]["extra_unsigned_charge_mean_above"],
            "longitudinal_n12_conserved_counterstream_example_below":
                results["contact"]["no_transverse_n12_kinematic_stock_mean_below"],
            "additional_charge_flux_at_first_quarter_above_in_magnitude":
                results["contact"]["first_negative_magnitude_above"]},
        "different_prescribed_control": {"winding": prior["relative_degree_throughout"],
                                         "field_returns": prior["field_return"],
                                         "pressure_balanced": prior["pressure_closed"]},
        "physical_route_map_derived": False, "period_is_electron_winding": False,
        "planar_flux_identified_as_charge": False, "physical_prediction": False}


def audit(root=ROOT):
    local, prior, closure = [load(root, name) for name in INPUTS]
    require(closure["inputs_sha256_lf"]["artifacts/systems/redistribution.json"]
            == INPUTS["artifacts/systems/redistribution.json"], "same inverse input")
    data = {"flow": spike_flow.audit(), "knot": spike_knot.audit(prior)}
    data["period"] = spike_period.audit(data["flow"])
    data["skin"] = spike_skin.audit(data["flow"], data["period"])
    data["contact"] = spike_contact.audit(prior, data["knot"])
    data["joint"] = joint(local, closure, data)
    return dict(checkpoint="1a3533d8168814fb49bc7c7c1b83c0d1e7b694f5",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False,
                formal_promotion=False, physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="conditional local flow and tests of the protected inverse current",
                empirical_reference=None, relative_error=None,
                open=["map from energy incidence to accessible surface paths",
                      "finite tip dynamics and total contact stress",
                      "signed carrier exchange and twist from the same responding state"])


def encode(data):
    return (json.dumps(data, allow_nan=False, indent=2, sort_keys=True)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--section", choices=SECTIONS)
    args = parser.parse_args()
    data = audit()
    if args.check or args.write:
        raw = encode(data)
        require(raw == encode(audit()), "repeat spike comparison")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "spikes result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
