"""Signed occupation pair in the lowest spherical Dirac doublet.

Use the two parity partners of a fixed ordinary spin projection. Energies
and frequencies here are multiplied by R, times are divided by R. The
Maxwell variation is projected on the same slice. See bubble_transport.md.
"""
import mpmath as mp

from .phase_bounds import check


def angle_state(x, y, d, chi, orientation=1):
    """Ball and equatorial loop on the round slice, charge measured in units of q.

    The signed results are Q/q, R times outward current/q, and R² times
    equatorial circulation/q. The two occupation changes have opposite signs.
    """
    check(orientation in (-1, 1) and 0 <= chi <= mp.pi, "angle and orientation")
    check(abs(x*x+y*y+d*d-1) <= 128*mp.eps, "pure state required")
    u = mp.sin(chi)
    return (4*d*u**3/(3*mp.pi), -4*y*u**3/mp.pi, 2*orientation*x*u**2/mp.pi)


def free(t, mu):
    """Launch at (x,y,d)=(0,0,1), with no fields. Proper time = R t."""
    p = mp.mpf("1.5")
    E = mp.hypot(mu, p)
    return (mu*p*(1-mp.cos(2*E*t))/E**2, -p*mp.sin(2*E*t)/E,
            (mu**2+p**2*mp.cos(2*E*t))/E**2)


def coefficients(mu, z, q=-1, sign=1):
    check(mu > 0 and z > 0 and q != 0 and sign in (-1, 1), "mass, field scale and sign")
    inertia = mp.pi**2*z
    return mu, mp.mpf("1.5"), q**2/(12*inertia), inertia, mp.mpf(q*sign)


def dynamics(state, coeff):
    """Bloch vector and the coefficient of sin²(chi) sin²(theta) dphi."""
    x, y, d, a, P = state
    mu, p, e, I, charge = coeff
    hx, hd = p-charge*a/2, mu+e*d
    return (-2*hd*y, 2*(hd*x-hx*d), 2*hx*y, P/I, charge*x-4*I*a)


def energy(state, coeff):
    x, _, d, a, P = state
    mu, p, e, I, charge = coeff
    return 2*(mu*d+p*x)+e*d*d+P*P/(2*I)+2*I*a*a-charge*a*x


def stationary(coeff):
    """Positive aligned equilibrium, distinct from a constrained energy minimum."""
    mu, p, e, I, charge = coeff
    b = charge**2/(8*I)
    check(p > e+b, "unique positive branch requires weak loading")
    lo, hi = mp.mpf(0), mp.mpf(1)
    for _ in range(mp.mp.prec+12):
        mid = (lo+hi)/2
        if mid == lo or mid == hi:
            break
        if p*mid > (mu+(e+b)*mid)*mp.sqrt(1-mid**2):
            hi = mid
        else:
            lo = mid
    d = (lo+hi)/2
    x = mp.sqrt(1-d*d)
    a = charge*x/(4*I)
    h = p/x-b
    state = x, mp.mpf(0), d, a, mp.mpf(0)
    check(max(map(abs, dynamics(state, coeff))) < 1000*mp.eps, "stationary comparison")
    # Retain the dynamical transverse Maxwell coordinate, not just the minimum in a.
    w = 4*h*(h-e*x*x)
    disc = (w-4)**2-8*h*charge**2*d*d/I
    check(disc > 0 and w > 0, "real separated squared frequencies for these controls")
    roots = [(w+4+s*mp.sqrt(disc))/2 for s in (-1, 1)]
    check(roots[0] > 0, "oscillatory constrained tangent")
    # Mean square leakage per occupied basis vector into the orthogonal complement.
    leak = 3*(4*e*d)**2/16+(charge*a)**2/4
    return state, roots, leak


def audit(p, prior):
    with mp.workdps(50):
        mu = p.masses[2]*p.radius
        z = sum(p.kinetic)
        old = prior["results"]["twist"]["controls"]
        check(mp.mpf(old["Z"]) == z and abs(p.radius-mp.mpf(old["R"])) < mp.mpf("1e-16"),
              "same local comparison")
        params = coefficients(mu, z)
        _, k, e, I, _ = params
        check(mu < k, "free passage through zero requires this ordering")
        crossing = mp.acos(-(mu/k)**2)/(2*mp.hypot(mu, k))
        x, y, d = free(crossing, mu)
        check(abs(d) < 50*mp.eps and y < 0, "initial transfer through median")
        state, roots, leak = stationary(params)
        fixed = angle_state(*state[:3], mp.pi/2)
        cap = mu/(k-e-1/(8*I))
        check(0 < state[2] < cap < mp.mpf(".00031") and leak > 0, "weak displacement")
        # The inherited orientation has a static comparison for either sign.
        other, other_roots, _ = stationary(coefficients(mu, z, sign=-1))
        check(state[3] == -other[3] and other_roots == roots, "spin reversal")
        def fmt(t):
            return mp.nstr(t, 18)
        return {
            "scope": "fixed round geometry, one angular doublet with signed reference deficit",
            "unit_sphere_in_observables": "d^2 + y^2 + x^2 = 1",
            "mu": fmt(mu), "positive_charge_factor_at_maximal_separation": fmt(4/(3*mp.pi)),
            "free": {"first_charge_zero_time_over_R": fmt(crossing),
                     "period_over_R": fmt(mp.pi/mp.hypot(k, mu)), "stationary_d": fmt(mu/mp.hypot(mu, k)),
                     "maximal_launch_R_squared_ddot_d": "-9"},
            "maxwell_projection": {
                "d": fmt(state[2]), "d_upper_bound": fmt(cap), "x": fmt(state[0]),
                "northern_charge_over_q": fmt(fixed[0]), "flux": "0", "A": fmt(state[3]),
                "squared_frequencies_times_R_squared": list(map(fmt, roots)),
                "mean_square_out_of_subspace_times_R_squared": fmt(leak),
                "linearly_bounded_inside_projection": True, "invariant_subspace_of_loaded_Dirac": False,
            },
            "localized_rest_electron_selected": False, "coupled_gravity_solved": False,
        }
