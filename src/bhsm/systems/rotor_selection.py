"""Compare three different loops on the retained geometry, without adding a rotor.

The horizontal transport concerns the v15.50 mechanical connection. The
Finkelstein--Rubinstein domain and the local Dirac spin bundle are separate.
All flux fractions are conditional controls. See docs/rotor_selection.md.
"""
from fractions import Fraction as Q
from math import gcd

import mpmath as mp

from .phase_bounds import check, val


def rotation(p, q):
    """Spin lift of the torus isometry acting on (z1,z2) in the spatial S³."""
    check(type(p) is int and type(q) is int and gcd(p, q) == 1, "primitive rotation")
    return {"weights": [p, q], "free_action": abs(p) == abs(q) == 1,
            "spin_endpoint": -1 if (p+q) % 2 else 1}


def split(d, phase=0):
    """Equal coherent semicircles in the fundamental. Phase in radians."""
    d, phase = mp.mpf(d), mp.mpf(phase)
    check(abs(d) < 1, "regular quotient orbit")
    lam = (1+d)/2
    return tuple(mp.cos(phase/2+s*mp.pi*lam)**2 for s in (1, -1))


def cap(d):
    """Fixed-radius identity-cap slice, d=cos(2 chi), constant lapse for the weight."""
    d = mp.mpf(d)
    check(0 <= d < 1, "regular post-cut cap")
    ratio = mp.sqrt(1-d*d)
    carrier = 2*(mp.asin(d)+d*ratio)/mp.pi
    lam = (1+d)/2
    symmetric = mp.sin(mp.pi*d/2)**2
    check(abs(symmetric-split(d)[0]) < 100*mp.eps, "two-route holonomy")
    return {"lambda": lam, "two_R4_over_LF": ratio, "carrier": carrier,
            "localized_weight": 1-carrier**2, "relative_inertia_density": ratio**3*(1-carrier**2),
            "fundamental_half_trace": mp.cospi(2*lam),
            "symmetric_exit": symmetric, "antisymmetric_exit": 1-symmetric,
            "covariant_angular_gap_squared": (1-d)**2/4}


def odd_state(plus_fraction):
    """Two normalized antiperiodic ground modes, pure ray for the phase test."""
    p = val(plus_fraction)
    check(0 <= p <= 1, "ground population fraction")
    j = p-Q(1, 2)
    return {"mean_J": j, "mean_J_squared": Q(1, 4), "variance": p*(1-p),
            "energy_times_inertia": Q(1, 8), "cyclic_phase_over_pi_mod_two": (1-2*j) % 2}


def filter_pair(positive, negative):
    """Orientation-preserving transmission of the balanced rotor pair.

    Return the angular moment per incident configuration, including empty
    channels. Each conditional mean refers only to the associated output.
    """
    a, b = val(positive), val(negative)
    check(0 <= min(a, b) and max(a, b) <= 1, "transmission probabilities")
    t, flux = (a+b)/2, (a-b)/4
    check(2*abs(flux) <= min(t, 1-t), "angular budget")
    return {"through": t, "through_moment": flux, "return_moment": -flux,
            "conditional_through_J": flux/t if t else None,
            "conditional_return_J": -flux/(1-t) if t < 1 else None,
            "abs_conditional_through_J_ceiling": min(t, 1-t)/(2*t) if t else None}


def audit():
    def strings(row):
        return {k: None if v is None else str(v) for k, v in row.items()}

    with mp.workdps(45):
        rows = []
        for d in ("0", ".25", ".5", ".75"):
            item = cap(d)
            inverse = 2*mp.asin(mp.sqrt(item["symmetric_exit"]))/mp.pi
            check(abs(inverse-mp.mpf(d)) < 100*mp.eps, "cap inverse")
            rows.append({"d": d, **{k: mp.nstr(v, 16) for k, v in item.items()}})
        phase_test = split(".5", mp.pi/2)
        check(abs(phase_test[0]-1) < 100*mp.eps and phase_test[1] < 100*mp.eps,
              "path selection control")
    return {
        "scope": "regular cap mechanical transport and conditional rotor diagnostics",
        "rotation_controls": [rotation(*pair) for pair in ((1, -1), (1, 1), (1, 0), (2, 1))],
        "full_diagonal_fiber_loop_contractible_in_Sp1": True,
        "identity_cap": rows,
        "two_route_assumptions": [
            "same endpoints, opposite semicircles, balanced coherent splitter and recombination",
            "parallel transport in the fundamental, no added phase for cap rows",
            "symmetric output is a test projection, not transmission through a material wall",
        ],
        "test_with_added_path_phase_pi_over_two_at_d_half": ["1", "0"],
        "odd_ground": {p: strings(odd_state(p)) for p in ("0", "1/2", "3/4", "1")},
        "balanced_input_two_port": [
            {"probabilities": [a, b], **strings(filter_pair(a, b))}
            for a, b in (("1/3", "1/3"), ("1", "0"), ("1", "1/2"), ("1", "1"))],
        "reciprocal_lossless_two_port_with_one_mode_per_orientation_filters_balance": False,
        "odd_rotor_energy_selects_signed_circulation": False,
        "flat_FR_sign_from_horizontal_phase_established": False,
        "physical_spin_derived": False, "physical_transmission_selected": False,
        "full_bubble_stability_established": False, "physical_prediction": False,
    }
