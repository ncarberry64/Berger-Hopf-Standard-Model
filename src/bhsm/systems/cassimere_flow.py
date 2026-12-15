"""Resolved compact spectral changes on the same axial background as compact_twist.

This is a comparison of finite blocks at fixed proper radius and lapse.
There is no absolute vacuum density or flat-space subtraction here.
"""
from fractions import Fraction as Q

import mpmath as mp

from . import compact_twist
from .phase_bounds import check


def nu(n, radius, dispersion=0):
    check(type(n) is int and n > 0 and radius > 0 and dispersion >= 0, "positive scalar mode")
    k2 = n*(n+2)/mp.mpf(radius)**2
    return mp.sqrt(k2*(1+dispersion*k2))


def shell_weight(n):
    """Sum of squared azimuthal generators between adjacent radial levels for cos(chi)."""
    check(type(n) is int and n >= 1, "positive shell")
    return Q(n*(n+1)*(n+2)*(n+3), 72)


def transition(omega1, omega2, coupling):
    """Vacuum energy coefficient for a real azimuthal pair (cos,sin)."""
    check(min(omega1, omega2) > 0, "positive frequencies")
    return -coupling**2*(omega2-omega1)**2/(2*omega1*omega2*(omega1+omega2))


def shell(n, radius, dispersion, rotation):
    w = shell_weight(n)
    return transition(nu(n, radius, dispersion), nu(n+1, radius, dispersion), rotation)*(
        mp.mpf(w.numerator)/(2*w.denominator))


def sine_integral(n):
    check(type(n) is int and n >= 0 and not n % 2, "even sine moment")
    v = mp.pi
    for j in range(2, n+1, 2):
        v = v*(j-1)/j
    return v


def recover(coefficients, q, spin, kappa, z, radius):
    """Mixing between n=1,2, l=1 by magnetic inversion and the momentum constraint."""
    check(q != 0 and z > 0 and radius > 0, "nonzero flux amplitude and positive scales")
    norm = mp.sqrt(6)/(5*sine_integral(4))
    moment = sum(t*sine_integral(2*j+2) for j, t in enumerate(coefficients, 1))
    from_field = norm*16*mp.pi*z*moment/(radius*q)
    from_metric = norm*3*kappa/(4*mp.pi*radius**3)*(spin*sine_integral(6)-2*q*sum(
        t*sine_integral(2*j+4) for j, t in enumerate(coefficients, 1))/3)
    return from_field, from_metric


def audit(p):
    with mp.workdps(52):
        q, spin, k, z, r = mp.mpf(-1), mp.mpf(".5"), p.kappa, sum(p.kinetic), p.radius
        series = compact_twist.solve(q, spin, k, z, r)
        field, metric = recover(series["coefficients"], q, spin, k, z, r)
        check(abs(field-metric) < mp.mpf("1e-23") and metric > 0, "same flow inversion")
        n1, n2 = nu(1, r), nu(2, r)
        energy = transition(n1, n2, metric)
        check(energy < 0 and energy == transition(n1, n2, -metric)
              and transition(n1, n1, metric) == 0, "orientation-even shift")
        return {
            "scope": "fixed slice scalar pair only, k=0, dispersion=0, normal kinetic control",
            "levels": [1, 2], "ell": 1, "real_azimuthal_pair": ["cos", "sin"],
            "mixing_from_einstein_constraint": mp.nstr(metric, 17),
            "mixing_from_magnetic_projection": mp.nstr(field, 17),
            "second_order_energy_coefficient": mp.nstr(energy, 17),
            "rigid_rotation_vacuum_coefficient": "0",
            "sign_under_spin_reversal": "even", "sign_under_charge_reversal": "even",
            "cosine_twist_shell_weight": "n(n+1)(n+2)(n+3)/72",
            "unsubtracted_energy_per_high_shell_for_unit_cosine": {
                "dispersion_zero": "-R n / 576", "dispersion_positive": "-R^2/(144 sqrt(B))",
            },
            "compact_minus_flat_evaluated": False, "physical_pressure_computed": False,
        }
