"""Recover linked compact sources from one pair of smooth polar spinors.

The instantaneous currents are Cauchy data. The conformal and axial
responses are leading comparisons on the same unperturbed round slice.
"""
import mpmath as mp

from . import compact_twist
from .phase_bounds import check


def shape(t, c):
    """c=cos(chi), t is the amplitude of the resolved even density mode."""
    t, c = map(mp.mpf, (t, c))
    check(-mp.mpf(4)/3 < t < mp.mpf(4)/5 and abs(c) <= 1, "smooth interior profiles only")
    f, g = 1+t*(c-mp.mpf(".25")), 1-t*(c+mp.mpf(".25"))
    return {
        "north": (1+c)*f, "south": (1-c)*g,
        "mean": 1+t*(c*c-mp.mpf(".25")), "half_difference": (1+3*t/4)*c,
        "canonical_swirl": 5*t*c/2,
    }


def enclosed(t, c, q=-1, sign=1):
    check(sign in (-1, 1), "spin orientation")
    shape(t, c)
    t, c = map(mp.mpf, (t, c))
    u = mp.sqrt(1-c*c)
    return 4*q*(1+3*t/4)*u**3/(3*mp.pi), 2*sign*t*u**5/(3*mp.pi)


def demand(t, speed=0):
    """Required q sign a at the charge maximum for zero second derivative."""
    check(abs(speed) < 1, "timelike moving cut")
    w = shape(t, 0)["mean"]
    d = 1+3*mp.mpf(t)/4
    return mp.mpf("1.5")*(1+(1+speed**2)*d/(2*w))


def loss(t, qa=0, speed=0):
    """Minus R² times the initial relative second derivative of enclosed charge."""
    d = 1+3*mp.mpf(t)/4
    return 4*shape(t, 0)["mean"]*(demand(t, speed)-qa)/d


def displacement(t, q, p):
    """Linearized Hamiltonian response with the homogeneous row subtracted."""
    r, z = p.radius, sum(p.kinetic)
    V = 2*mp.pi**2*r**3
    e, _ = enclosed(t, 0, q)
    matter = 2*p.masses[2]*t/V
    electric = -e*e/(32*mp.pi**2*z*r**4)
    psi = p.kappa*r**2*(matter+electric)/10
    return {
        "matter_quadrupole": matter, "electric_quadrupole": electric,
        "conformal_quadrupole": psi, "relative_equator_radius_change": -psi/4,
        "relative_meridian_length_change": psi/4,
        "shape_ratio_change": psi/2, "electrostatic_energy": 3*e**2/(64*z*r),
    }


def comparison(t, p, sign=1):
    t = mp.mpf(t)
    q = -1
    e, j = enclosed(t, 0, q, sign)
    k, z, r = p.kappa, sum(p.kinetic), p.radius
    # Test the stationary response to the instantaneous sources only.
    data = compact_twist.solve(e, j, k, z, r)
    a = sum(data["coefficients"])
    chi = q*sign*a
    error = data["error"]
    check(chi+error < demand(t) and loss(t, chi) > 0, "insufficient axial support")
    return {
        "t": t, "charge_separation_coefficient": 1+3*t/4, "northern_charge": e,
        "northern_canonical_angular": j, "stationary_test_connection": a,
        "stationary_test_q_sign_a": chi, "required_q_sign_a": demand(t),
        "initial_loss_empty_magnetic": loss(t), "initial_loss_with_test_field": loss(t, chi),
        "initial_loss_with_moving_cut_speed_half": loss(t, chi, mp.mpf(".5")),
        "axial_series_error_bound_exact_arithmetic": error, **displacement(t, q, p),
    }


def audit(p, prior):
    controls = prior["results"]["twist"]["controls"]
    with mp.workdps(48):
        check(mp.mpf(controls["q"]) == -1 and mp.mpf(controls["spin"]) == mp.mpf("0.5"),
              "previous compact comparison inputs")
        check(32/(15*mp.pi) < 1 and 8/(9*mp.pi) < mp.mpf(".5"), "normalization obstruction")
        rows = []
        for t in ("-1", "0", ".5", ".75"):
            row = comparison(t, p)
            rev = comparison(t, p, -1)
            for name, v in row.items():
                parity = -1 if name in ("northern_canonical_angular", "stationary_test_connection") else 1
                check(rev[name] == parity*v, "orientation parity")
            rows.append({name: mp.nstr(v, 17) for name, v in row.items()})
        return {
            "scope": "normalized opposite-parity envelopes, held initial slice, separate metric comparisons",
            "allowed_t": "-4/3 < t < 4/5",
            "absolute_charge_ratio_supremum": "32/(15 pi)",
            "absolute_northern_angular_supremum": "8/(9 pi)",
            "previous_unit_charge_and_half_angular_supported_by_one_pair": False,
            "controls": rows, "stationary_axial_response_suffices_for_retention": False,
            "moving_cut_reverses_loss": False, "shape_amplitude_dynamically_selected": False,
            "conformal_response_order": "first variation, homogeneous source removed",
            "self_consistent_Einstein_Dirac_solution": False,
        }
