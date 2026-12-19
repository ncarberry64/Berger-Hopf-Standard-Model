"""Local, first-order geometry-induced magnetic dipole, and the saved Hopf rest profile.

r=L x. Signs use D=-i∇-q A. E and B are measured by the normal observers.
The Hopf seed test reconstructs a required source, not a new Dirac solution.
"""
from fractions import Fraction as Q

import mpmath as mp

from . import hopf_zero
from .phase_bounds import check


def profile(x):
    """Dimensionless readings for the spin-up flat pullback. Q_el=q F."""
    check(x >= 0, "radius must be nonnegative")
    x = mp.mpf(x)
    d = 1+x*x
    f = 2*(mp.atan(x)-x/d)/mp.pi
    df = 4*x*x/(mp.pi*d*d)
    a0 = 6*x*x/d**2
    mechanical = -4*x**5/(3*mp.pi*d**3)
    jc = f/2+2*x**3*(x*x-1)/(3*mp.pi*d**3)
    return {
        "fraction": f, "derivative": df, "aligned_J": (f-x*df/3)/2,
        "hopf_mechanical_J": mechanical, "hopf_canonical_J": jc,
        "hopf_total_J_with_seed": jc-2*f*a0/3,
        "seed_q_a": a0, "seed_q_L_squared_operator": 24*x*x*(5-x*x)/d**4,
    }


def kernel(x, source, coordinate_fixed=False):
    """Return integrand of mu L/(G q), including current choice.

    coordinate_fixed uses omega=infinity-matched; exchange order in
    (2/3) integral r Q omega dr using integral_0^x y F(y) dy.
    """
    check(x >= 0, "radius must be nonnegative")
    if not x:
        return mp.mpf(0)
    data = profile(x)
    j = data[source]
    if coordinate_fixed:
        prefix = ((x*x+3)*mp.atan(x)-3*x)/mp.pi
        return 4*j*prefix/x**4
    return 2*j*data["fraction"]/x**2


def _integrate(fn):
    return mp.quad(fn, [0, 1, mp.inf])


def obstacle_packet(b, q, m, spin):
    """Signed smooth tangent current from the gradient of a normalized packet.

    This identifies the h profile of obstacle_flow only in the Pauli comparison.
    """
    b, q, m, spin = map(mp.mpf, (b, q, m, spin))
    check(b > 0 and m > 0, "positive width and mass")
    density_scale = 4/(mp.pi**2*b**3)
    h = 6*density_scale*spin/(b*b)
    return {"density_scale": density_scale, "charge_swirl": q*h/m,
            "momentum_swirl": h/2, "magnetic_moment": (q*h/m)*mp.pi**2*b**5/24,
            "angular_momentum": (h/2)*mp.pi**2*b**5/12}


def inclusion_check():
    def fraction(x):
        return 2*(mp.atan(x)+x*(x*x-1)/(1+x*x)**2)/mp.pi
    coefficient = _integrate(lambda x: (fraction(x)/x)**2)
    check(mp.almosteq(mp.pi*coefficient, mp.mpf("2.5")), "tangent profile concentration")
    for b in (5, 9):
        for spin in (mp.mpf("0.5"), mp.mpf("-0.5")):
            state = obstacle_packet(b, -1, 8, spin)
            check(mp.almosteq(state["angular_momentum"], spin)
                  and mp.almosteq(state["magnetic_moment"], -spin/8), "spin projection")
    return {"profile": "4/[pi^2 b^3 (1+r^2/b^2)^3]",
            "charge_swirl": "24 q S/(pi^2 m b^5)", "momentum_swirl": "12 S/(pi^2 b^5)",
            "integrated_angular": "S", "integrated_direct_moment": "q S/m",
            "isolated_bending_ratio_normal": "25 G m/(6 pi b)",
            "spin_orientation_supplied": True}


def audit(p, electron):
    with mp.workdps(48):
        check(electron["results"]["hopf"]["first_crossings"][0]["abs_connection"] == "3/2"
              and not electron["results"]["hopf"]["electron_identified"],
              "expected previous Hopf control")
        x = mp.mpf("1.75")
        n = hopf_zero.flat_profile(x, mp.mpf(1))["unit_spinor_density"]
        check(mp.almosteq(4*mp.pi*x*x*n, profile(x)["derivative"]), "inherited spin density")
        compact = _integrate(lambda t: (profile(t)["fraction"]/t)**2)
        central = _integrate(lambda t: profile(t)["derivative"]/t)
        check(mp.almosteq(mp.pi*compact, 1) and mp.almosteq(mp.pi*central, 2),
              "local compactness integrals")
        # Different mechanical preparations. Reversing q flips the magnetic response.
        cases = (("aligned_J", False, Q(5, 6)), ("aligned_J", True, Q(2, 3)),
                 ("hopf_canonical_J", False, Q(13, 12)),
                 ("hopf_mechanical_J", False, Q(-1, 4)))
        moments = {}
        for name, fixed, ratio in cases:
            answer = mp.pi*_integrate(lambda t: kernel(t, name, fixed))
            check(abs(answer-ratio.numerator/mp.mpf(ratio.denominator)) < mp.mpf("1e-36"),
                  "moment integral")
            moments[name+("_coordinate_fixed" if fixed else "_normal")] = str(ratio)
        # q L int L_flat a0 dr; the derivative at either end is zero.
        req = _integrate(lambda t: profile(t)["seed_q_L_squared_operator"])
        check(abs(req-3*mp.pi) < mp.mpf("1e-39"), "axial Maxwell test")
        # Project full matter and electromagnetic momenta. The electrostatic field
        # here is the one sourced by q n, with no free charge at infinity.
        jm = _integrate(lambda t: 4*t**4*(t*t-5)/(3*mp.pi*(1+t*t)**4))
        jem = _integrate(lambda t: 2*profile(t)["derivative"]*profile(t)["seed_q_a"]/3)
        check(abs(jm) < mp.mpf("1e-40") and mp.almosteq(jem, mp.mpf(".5")),
              "angular momentum inventory")
        mr = p.masses[2]*p.radius
        check(mr < 1, "scale comparison changed")
        return {
            "scope": "local flat pullback, weak axial response, prescribed signed unit orientation",
            "tangent_flow": inclusion_check(),
            "aligned_packet": {
                "mu_bend_over_q_spin_over_m_normal": "(5/3) G m integral F^2/r^2 dr",
                "mu_bend_over_q_spin_over_m_coordinate_fixed": "(4/3) G m integral F^2/r^2 dr",
                "upper_bound_normal_for_common_density": "(5/3) |Newtonian potential at center|",
                "inherited_m_times_R": mp.nstr(mr, 17),
                "nonrelativistic_local_window_in_saved_slice": False,
                "L_times_integral_F_squared_over_r_squared": "1/pi",
            },
            "pi_times_mu_times_L_over_Gq_by_prescribed_source": moments,
            "seed": {
                "mechanical_angular": "0", "electromagnetic_angular_with_radial_E": "1/2",
                "asymptotic_magnetic_dipole": "0",
                "limit_r_omega_prime_required_normal": "-360 pi^2 Z/(q^2 L)",
                "limit_r4_omega_prime_required_normal": "96 pi Z L^2/q^2",
                "limit_r4_omega_prime_from_total_J": "-3 G",
                "integral_q_L_times_required_axial_source": "3 pi",
                "regular_normal_zero_current_reproduces_seed": False,
                "coordinate_fixed_zero_current_reproduces_seed": False,
                "electrostatic_Dirac_state_resolved": False,
            },
            "physical_g_factor_derived": False,
        }
