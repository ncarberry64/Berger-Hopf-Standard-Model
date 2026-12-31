"""Two charge readings from the same optical geometry, without trajectory replay."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import os
import sys

if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import loop_charge, loop_launch
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/selection.json": "a5f712ae4f3e82ed9d7f79d587a454b6d08af5f4cc824ccc4f0dbf3678372931",
    "artifacts/systems/handedness.json": "8fa76504141ef226a0ad7466bb1c19ddc171ee67915c1bdf4d8525242cfe86fe",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660"
}
OUTPUT = Path("artifacts/systems/loop_charge.json")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)["results"]


def orientation(n, parent, reverse):
    """Use the two unsigned rotation eigenvalues in child and return order."""
    turn = -1 if reverse else 1
    levels = [turn*.5, turn*(n+.5)]
    occupation = loop_charge.resolve([[levels[0], 0], [0, levels[1]]], parent)
    weights = occupation.diagonal().real.tolist()
    require(weights == [turn, -turn], "angular signs")
    return dict(second_rotation=levels, parent_second=parent,
                hopf_phase=[turn*(n+1)]*2, number_flow_signs=[1, -1],
                solved_occupation=weights, electric_weight_in_e=[-w for w in weights])


def audit(root=ROOT):
    circ, sel, hand, electron = [load(root, k) for k in INPUTS]
    launch = circ["moving"]["selected"]
    n = launch["power"]
    parent = -launch["angular_numbers"][1]
    params = electron["hopf"]["local_static"]
    radial = sel["radial"]
    require(n == 5 and float(params["kinetic_control_Z"]) == 16 and
            0 < float(params["mR"])*1.01 < .0005 and
            max(abs(circ["streams"][s+"_scale_change"]) for s in ("min", "max")) < .01,
            "comparison parameters")
    require(circ["joint"]["inferred_stationary_pressure_and_momentum"] and
            sel["coupled"]["selected"]["second_angular"] == 0 and
            sel["escape"]["trial_angular_numbers"] == [n, -parent], "parent balance")
    # Labels come from the angular inventory before any charge history is read.
    branches = [orientation(n, parent, reverse) for reverse in (False, True)]
    controls = [loop_charge.free_control(row["power"]) for row in circ["moving"]["scan"]]
    require(all(c["free_child_charge_in_e"] == -row["free_contrast"]
                for c, row in zip(controls, circ["moving"]["scan"])), "free calibration")
    bounds = [loop_charge.cycle_bound(radial[k], radial["strong"]["mix"])
              for k in ("order", "check_order")]
    floor = min(b["contrast_lower"] for b in bounds)
    comparisons = {}
    for k in ("weak", "strong"):
        trial = radial[k]
        values = trial["history"]["charge"]
        require(trial["mix"] <= 1/32 and
                trial["charge_min"] > floor and
                trial["current_range"][0]/2 > bounds[0]["single_stream_hopf_lower"],
                "saved extrema versus continuous bounds")
        comparisons[k] = dict(saved_points=len(values),
                              original_half_in_e=[-trial["charge_max"], -trial["charge_min"]],
                              conjugate_half_in_e=[trial["charge_min"], trial["charge_max"]],
                              unsigned_child_flow_range=[j/2 for j in trial["current_range"]])
    samples = []
    for row in hand["samples"]:
        t = row["time_over_pi"]
        h = radial["strong"]["history"]
        i = h["time_over_pi"].index(t)
        q = h["charge"][i]
        require(q > floor and row["child_half_charge_in_e"] == -q and
                row["field_pairing"] == h["curl"][i], "saved sign comparison")
        samples.append(dict(time_over_pi=t, field_pairing_both=h["curl"][i],
                            original_half_in_e=-q, conjugate_half_in_e=q))
    require(samples[0]["field_pairing_both"]*samples[1]["field_pairing_both"] < 0,
            "field sign reversal")
    coupled = sel["coupled"]["selected"]
    require(coupled["growth_rate"] > 0, "preserve adverse result")
    releases = loop_launch.audit({"results": electron}, launch["pair_energy"])
    return dict(checkpoint="b765ec03749d64a630fbe04254da9729ac4f3675", inputs_sha256_lf=INPUTS,
                status="conditional optical symmetry and finite radial inequalities",
                assumptions=["two orthogonal columns, one addition and one vacancy, adopted electron generator",
                             "no independent angular load on the second circle, inferred parent momentum retained",
                             "conjugation-compatible reference, both phase sectors and reversed Maxwell data allowed",
                             "stationary branch near the free level, fixed scale, absolute optical mass below 0.0005",
                             "radial bounds only for the stated truncations and launch, no continuum time estimate"],
                results=dict(releases=releases, branches=branches, operator_checks=loop_charge.phase_test(), free_controls=controls,
                             radial_inequalities=bounds, sampled_comparison=comparisons,
                             reversal=samples, conjugate_history_by_symmetry=True,
                             stationary_contrast_floor_fixed_scale=circ["moving"]["fixed_point"]["equator_contrast_floor"],
                             stationary_half_magnitude=circ["joint"]["charge_contrast"],
                             fourfold_growth_retained=coupled["growth_rate"],
                             spread_half_magnitude=sel["escape"]["trials"][-1]["contrast"]),
                open=["creation of the signed reference and choice of phase history by the parent",
                      "neutral rays alone do not distinguish the conjugates",
                      "electric unit and physical positron identification",
                      "change of both angular directions, continuum stability and recovery"],
                physical_prediction=False, empirical_reference=None, relative_error=None,
                formal_promotion=False, FULL_BHSM_COMPLETE=False)


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = encode(audit())
    require(raw == encode(audit()), "repeat calculation")
    if args.write:
        (ROOT/OUTPUT).write_bytes(raw)
    if args.write or args.check:
        require((ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n") == raw, "loop_charge record")
        print("Verified", OUTPUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
