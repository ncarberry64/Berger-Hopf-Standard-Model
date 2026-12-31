"""Separate the author's charge convention from electric handedness on saved trajectories."""
import argparse
import hashlib
import json
from math import pi
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("artifacts/systems/handedness.json")
INPUTS = {
    "artifacts/systems/selection.json": "a5f712ae4f3e82ed9d7f79d587a454b6d08af5f4cc824ccc4f0dbf3678372931",
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/differential.json": "0db1db323307e61506b0b8b4882bd6eabc9c539b7a22eee2754c2d4020cc36b8",
}


def check(condition, description):
    if not condition:
        raise ValueError(description)


def load(root, key):
    data = (root/key).read_bytes().replace(b"\r\n", b"\n")
    check(hashlib.sha256(data).hexdigest() == INPUTS[key], "changed record "+key)
    return json.loads(data)["results"]


def sign_margin(history):
    """Error threshold for preserving the sign on the entire optical interval."""
    t, d = history["time_over_pi"], history["dipole"]
    check(len(t) == len(d) and t[0] == 0 and t[-1] == 2 and
          all(x < y for x, y in zip(t, t[1:])), "interval coverage")
    gap = pi*max(y-x for x, y in zip(t, t[1:]))
    # Exact |D'| <= 2. A nearest sample is within half a gap.
    return min(d)-gap-.5


def audit(root=ROOT):
    selection, circulation, differential = [load(root, k) for k in INPUTS]
    ends = differential["link"]["branches"]
    check([ends[k]["charge"] for k in ("arrival", "departure", "inside", "outside")] ==
          [-1, 1, 0, 0] and ends["arrival"]["rotation_2pi"] ==
          ends["departure"]["rotation_2pi"] == -1, "signed endpoints")
    paths = circulation["streams"]
    one_way = paths["equatorial_one_way_power"]
    check(one_way > 0 and paths["equatorial_net_power"] == 0 and
          paths["equatorial_normal_pressure"] > 0 and circulation["joint"]["charge_contrast"] > 0,
          "signed regional charge with balanced energy passage")
    radial = selection["radial"]
    history = radial["strong"]["history"]
    rows = []
    for field in radial["contact"]:
        t = field["time_over_pi"]
        i = history["time_over_pi"].index(t)
        curl = history["curl"][i]
        contrast = history["charge"][i]
        check(field["sign"]*curl > 0 and field["signed_pairing_floor"] > 0,
              "agreement of local and integrated signs")
        rows.append(dict(time_over_pi=t, field_pairing=curl,
                         child_half_charge_in_e=-contrast, return_half_charge_in_e=contrast))
    check({f["sign"] for f in radial["contact"]} == {-1, 1} and
          min(history["charge"]) > .96, "field reversal at fixed charge sign")
    margin = sign_margin(history)
    check(margin > .15, "dipole margin")
    return dict(checkpoint="597cfcc8cc68136fd8d317c6744458425c118e5c",
                inputs_sha256_lf=INPUTS, status="author clarification and conditional sign test",
                assumptions=["stable electromagnetic seed geometry is achiral",
                             "opposite handedness of the surrounding differential manifests as opposite charge",
                             "the saved positive contrast counts the added electron in the child half",
                             "one unit of each occupation, causal conserved currents in the optical chart"],
                results=dict(samples=rows, sampled_charge_sign_change=False,
                             stationary_middle_cut=dict(energy_each_way=one_way, net_power=0.,
                                                        parent_pressure=paths["equatorial_normal_pressure"],
                                                        child_half_charge_in_e=-circulation["joint"]["charge_contrast"]),
                             minimum_sampled_contrast=min(history["charge"]),
                             dipole_error_threshold_strict=round(margin, 10),
                             continuous_sign_interval_certified=False, differential_order_parameter_derived=False,
                             positron_dynamics_solved=False, flavor_map_derived=False),
                physical_prediction=False, empirical_reference=None, relative_error=None,
                formal_promotion=False, FULL_BHSM_COMPLETE=False)


def encode(report):
    return (json.dumps(report, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = encode(audit())
    check(raw == encode(audit()), "repeat sign test")
    if args.write:
        (ROOT/OUT).write_bytes(raw)
    if args.check or args.write:
        check(raw == (ROOT/OUT).read_bytes().replace(b"\r\n", b"\n"), "sign record")
        print("Verified", OUT.as_posix())
    else:
        print(raw.decode())


if __name__ == "__main__":
    main()
