"""External obstacle comparison using the reduced BHSM interval kernel.

The positive delta loads below are scattering controls. They are not
material couplings of BHSM. Keep the vacuum interaction and the separate
compact-space subtraction distinct.
"""
import mpmath as mp

from .phase_bounds import check


def interaction(k, gap, left, right, *, other_path=None):
    """Interaction determinant ratio and minus its logarithmic gap derivative.

    If another path is present its length changes oppositely to the gap.
    Hold both obstacle strengths fixed. Infinite strength is the ideal limit.
    """
    k, a, u, v = map(mp.mpf, (k, gap, left, right))
    check(all(mp.isfinite(t) and t > 0 for t in (k, a)) and u >= 0 and v >= 0,
          "positive inverse length and gap, nonnegative loads required")
    if other_path is None:
        if not u or not v:
            return mp.mpf(1), mp.mpf(0)
        y = 2*k*a+mp.log1p(2*k/u)+mp.log1p(2*k/v)
        det = -mp.expm1(-y)
        return det, -2*k*mp.exp(-y)/det

    b = mp.mpf(other_path)
    check(mp.isfinite(b) and b > 0, "positive return length required")
    if not u or not v:
        return mp.mpf(1), mp.mpf(0)
    z = 2*k*mp.tanh(k*(a+b)/2)
    loss = mp.log1p(z/u)+mp.log1p(z/v)
    common = mp.exp(-loss)/mp.cosh(k*(a+b)/2)**2
    det = -mp.expm1(-loss)+common*mp.sinh(k*a)*mp.sinh(k*b)
    return det, common*k*mp.sinh(k*(a-b))/det


def plane(gap, left, right):
    """One zero-temperature scalar polarization, hbar=c=1, per unit area."""
    a = mp.mpf(gap)
    interaction(1, a, left, right)

    def integrand(x, energy):
        if not x:
            return mp.mpf(0)
        det, force = interaction(x/(2*a), a, left, right)
        return x*x*(mp.log(det) if energy else force)

    return tuple(mp.quad(lambda x: integrand(x, energy), [0, 1, mp.inf])/(32*mp.pi**2*a**3)
                 for energy in (True, False))


def audit():
    """Reproduce the ideal limit and quantify a partially transmitting control."""
    with mp.workdps(35):
        e, p = plane(1, mp.inf, mp.inf)
        check(abs(2*e+mp.pi**2/720)+abs(2*p+mp.pi**2/240) < mp.mpf("1e-28"),
              "ideal two-polarization benchmark")
        en, pr = plane(1, 1, 1)
        check(e < en < 0 and p < pr < 0 and pr != 3*en,
              "partial transmission or fixed-load derivative")
        check(interaction(1, 1, 0, 1) == (1, 0), "transparent limit")
        paths = [interaction(1, a, 1, 1, other_path=4-a) for a in (1, 2, 3)]
        check(paths[0][1] < 0 and paths[1][1] == 0 and paths[2][1] == -paths[0][1]
              and paths[0][0] == paths[2][0] < paths[1][0] < 1, "opposite paths")

        return {
            "status": "conditional external obstacle benchmark",
            "assumptions": ["zero temperature, hbar=c=1, parallel infinite planes",
                            "one scalar channel with prescribed nonnegative delta loads",
                            "separate two-route interval control at zero holonomy"],
            "unit_gap_unit_loads": {
                "energy_per_area": mp.nstr(en, 17), "pressure": mp.nstr(pr, 17),
                "pressure_fraction_of_one_ideal_channel": mp.nstr(pr/p, 17)},
            "ideal_two_polarization": {"energy_per_area": "-pi^2/(720 a^3)",
                                       "pressure": "-pi^2/(240 a^4)"},
            "transparent_interaction_pressure": "0",
            "two_routes_k1_unit_loads_total_length4": [
                {"gap": a, "ratio": mp.nstr(d, 17), "minus_log_derivative": mp.nstr(f, 17)}
                for a, (d, f) in enumerate(paths, 1)],
            "bhsm_obstacle_law_derived": False, "classical_flow_sufficient": False,
            "additional_force_claimed": False, "physical_prediction": False,
            "empirical_reference": None, "relative_error": None,
        }
