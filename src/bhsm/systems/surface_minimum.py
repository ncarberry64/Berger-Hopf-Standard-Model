"""Sharp free Maxwell comparisons on a round spatial three-sphere.

Energy readouts use R times proper energy. The two dimensionless shift
coefficients multiply the opposite Hopf generators in conformal time.
No action quantum or physical photon coefficient is selected.
"""
from fractions import Fraction as Q

from . import hopf_radiation, slice_current
from .phase_bounds import check, val


def representation(m, sign):
    """Return the homogeneous level and the two doubled SU(2) spins."""
    check(type(m) is int and m >= 2 and type(sign) is int and sign in (-1, 1),
          "require a signed coexact shell m >= 2")
    left, right = (m, m-2) if sign == 1 else (m-2, m)
    return {"level": right, "twice_left": left, "twice_right": right,
            "dimension": (left+1)*(right+1), "ordinary_spin_range": [1, m-1],
            "ordinary_2pi_sign": (-1)**(left+right)}


def inventory(rows, a=0, b=0):
    """Rows are (m, curl sign, Hopf + weight, Hopf - weight, action).

    Action is energy divided by m/R for a free oscillator. All weights
    refer to 2-pi-periodic spatial generators. Use signed a,b with |a|+|b|<1.
    """
    a, b = val(a), val(b)
    speed = abs(a)+abs(b)
    check(speed < 1, "require a globally timelike generator")
    plus, minus, u, jp, jm, higher = (Q(0),)*6
    for m, sign, p, q, action in rows:
        rep = representation(m, sign)
        for weight, limit in ((p, rep["twice_left"]), (q, rep["twice_right"])):
            check(type(weight) is int and weight in range(-limit, limit+1, 2),
                  "weight outside the curl representation")
        i = val(action)
        check(i >= 0, "require nonnegative mode action")
        if sign == 1:
            plus += i
        else:
            minus += i
        jp += p*i
        jm += q*i
        u += m*i
        if m > 2:
            higher += m*i
    total, helicity = plus+minus, plus-minus
    gap = u-2*total
    rotating = u-a*jp-b*jm
    floor = 2*((1-abs(a))*plus+(1-abs(b))*minus)
    check(u >= 2*total >= 2*abs(helicity) and higher <= 3*gap, "action bound")
    check(rotating >= floor+(1-speed)*gap, "rotating energy bound")
    return {"R_energy": u, "action": total, "optical_helicity": helicity,
            "J_plus": jp, "J_minus": jm, "J_alpha": (jp+jm)/2,
            "R_excess": gap, "R_higher_energy": higher,
            "R_rotating_energy": rotating, "R_minimum_at_fixed_actions": floor,
            "R_rotating_excess_bound": (1-speed)*gap}


def positive_triplet(electric, magnetic):
    """Instantaneous positive Killing-frame amplitudes scaled by sqrt(Z V R)."""
    e, b = tuple(map(val, electric)), tuple(map(val, magnetic))
    check(len(e) == len(b) == 3, "three components per field")
    u = sum(x*x for x in (*e, *b))/2
    j = tuple(e[i]*b[k]-e[k]*b[i] for i, k in ((1, 2), (2, 0), (0, 1)))
    imbalance = sum(x*x-y*y for x, y in zip(e, b))/2
    parallel = sum(x*y for x, y in zip(e, b))
    deficit = u**2-sum(x*x for x in j)
    check(deficit == imbalance**2+parallel**2, "Maxwell momentum identity")
    return {"R_energy": u, "action": u/2, "optical_helicity": u/2,
            "J_plus": j[2], "J_alpha": j[2]/2, "null_deficit": deficit}


def concentration(fraction, signed_fraction):
    """Bound the energy fraction F of any set of volume fraction f at m=2.

    signed_fraction = optical helicity / action. Return a squared bound
    for |F-f| and a sign-independent upper limit for F.
    """
    f, h = val(fraction), val(signed_fraction)
    check(0 <= f <= 1 and abs(h) <= 1, "invalid volume or helicity fraction")
    beta = f*(2-f)
    return {"squared_deviation_limit": (1-h*h)*(f*(1-f))**2,
            "any_helicity_upper": beta,
            "full_confinement_minimum_excess_fraction": (1-beta)/3}


def _text(row):
    return {key: str(v) for key, v in row.items()}


def audit():
    """Check the stored curl convention, excitation bounds and charge contrast."""
    from bhsm.interface.aether_nonabelian_coexact_vertex_v16_03 import coexact_curl_basis

    for level, expected in ((0, (2, 2, 2)), (2, (-2, 4, 4, 4, 4, 4))):
        ev = coexact_curl_basis(level)["coexact_eigenvalues"]
        check(all(abs(x-y) < 1e-12 for x, y in zip(ev, expected, strict=True)),
              "unexpected angular block")
    standing = positive_triplet((0, 0, 0), (1, 1, 0))
    circular = positive_triplet((1, 0, 0), (0, 1, 0))
    check(standing["action"] == circular["action"] == Q(1, 2)
          and standing["J_alpha"] == 0 and circular["J_alpha"] == Q(1, 2),
          "circulation versus occupation")
    weighted = inventory([(2, 1, 2, 0, Q(3, 4)), (2, -1, 0, -2, Q(1, 4))],
                         a=Q(2, 5), b=-Q(1, 5))
    check(weighted["R_rotating_energy"] == weighted["R_minimum_at_fixed_actions"] == Q(13, 10),
          "sharp rotation test")

    # Reuse both endpoints of the magnetic-to-electric transfer on D > 1/2.
    f = Q(1, 4)
    mixed = concentration(f, 0)
    fractions = [hopf_radiation.tube(1-2*f, phase, 0)["energy"]/2 for phase in (1, -1)]
    check(fractions[0] == mixed["any_helicity_upper"]
          and all((x-f)**2 == mixed["squared_deviation_limit"] for x in fractions),
          "lowest-shell concentration")
    leg = slice_current.current(3, 4, (Q(3, 5), 0, Q(4, 5)), 0, 0, (0, 0, 0))
    check(leg["charge"] == -1, "unexpected structural lepton charge")
    return {
        "scope": "conditional free source-free Maxwell field on a stationary round S3",
        "units": "c=1, energies multiplied by R, common positive field coefficient",
        "lowest_R_frequency": 2, "next_R_frequency": 3,
        "saved_positive": representation(2, 1), "other_curl": representation(2, -1),
        "minimum_R_energy_per_action": 2, "nonzero_classical_energy_infimum": 0,
        "infimum_attained_by_nonzero_field": False,
        "same_positive_triplet": {"standing": _text(standing), "circulating": _text(circular)},
        "rotation_example": {"a": "2/5", "b": "-1/5", **_text(weighted)},
        "quarter_volume": {"one_curl_energy_fraction": str(f), "both_curls": _text(mixed),
                           "transfer_extremes": list(map(str, fractions))},
        "sourceless_enclosed_charge": "0", "charged_leg_structural_charge": str(leg["charge"]),
        "physical_action_selected": False, "physical_photon_pole_derived": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
