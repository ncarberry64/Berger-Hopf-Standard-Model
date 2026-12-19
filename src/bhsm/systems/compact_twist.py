"""Stationary axial response of a neutral round three-sphere, to first order in spin.

The displaced electric and canonical angular profiles are prescribed controls.
The electromagnetic momentum enters the Einstein constraint. See docs/compact_twist.md.
"""
import mpmath as mp

from .phase_bounds import check


def inverse(coefficients):
    """Invert L = -d²/dχ² + 2/sin²χ on sum c_j sin^(2j)χ, j starting at 1."""
    out = list(coefficients)
    for j in range(len(out), 0, -1):
        out[j-1] /= 4*j*j
        if j > 1:
            out[j-2] += (2*j-2)*(2*j+1)*out[j-1]
    return tuple(out)


def solve(q, spin, kappa, z, R, terms=9):
    """Convergent series for two regular endpoints. Error bound in exact arithmetic."""
    q, spin, kappa, z, R = map(mp.mpf, (q, spin, kappa, z, R))
    check(min(z, R) > 0 and kappa >= 0 and type(terms) is int and terms > 0,
          "positive scales, nonnegative gravity and positive series count")
    lam = kappa*q*q/(8*mp.pi**2*z*R**2)
    source = 3*kappa*q*spin/(16*mp.pi**2*z*R**2)
    ratio = lam*7/32
    check(ratio < 1, "Neumann majorant requires a smaller electric loading")
    part = inverse((mp.mpf(0), source))
    total = [mp.mpf(0)]*(terms+1)
    for _ in range(terms):
        for i, val in enumerate(part):
            total[i] += val
        # Apply -lambda L^-1 sin² to the last iterate.
        part = inverse((mp.mpf(0), *(-lam*v for v in part)))
    return {"coefficients": tuple(total), "lambda": lam, "source": source,
            "error": abs(source)*7/32*ratio**terms/(1-ratio)}


def read(solution, q, spin, kappa, z, R, x, theta):
    """Fields in the normal frame and integrated sources at an interior polar angle."""
    h, c = mp.sin(x), mp.cos(x)
    check(0 < x < mp.pi, "interior point required")
    a = da = la = mp.mpf(0)
    for j, t in enumerate(solution["coefficients"], 1):
        a += t*h**(2*j)
        da += 2*j*t*h**(2*j-1)*c
        la += t*h**(2*j-2)*(4*j*j*h*h-(2*j-2)*(2*j+1))
    charge = q*h**3
    jc = spin*h**5
    jtot = jc-2*charge*a/3
    twist = -3*kappa*jtot/(4*mp.pi*R**3*h**4)
    matters = (5*spin*h**4*c-2*q*h*h*c*a)*3/(8*mp.pi*R**5*h**4)
    er = charge/(4*mp.pi*z*R**2*h*h)
    br = 2*a*mp.cos(theta)/(R**2*h*h)
    bt = -da*mp.sin(theta)/(R**2*h)
    return {"electric_flux": charge, "canonical_angular": jc, "total_angular": jtot,
            "matter_momentum_coefficient": matters, "omega_derivative": twist, "a": a,
            "Er": er, "Br": br, "Btheta": bt, "E_dot_B": er*br,
            "hemisphere_flux": 2*mp.pi*a, "maxwell_residual": z*la/R+charge*twist/(4*mp.pi)}


def audit(p):
    with mp.workdps(55):
        k, z, r = p.kappa, sum(p.kinetic), p.radius
        q, spin = mp.mpf(-1), mp.mpf("0.5")
        args = q, spin, k, z, r
        data = solve(*args)
        vals = read(data, *args, mp.pi/2, mp.pi/3)
        change = data["source"]*7/32
        check(data["lambda"] < 1 and change < vals["a"] < 0 and vals["E_dot_B"] > 0
              and 0 < vals["total_angular"] < spin and data["error"] < mp.mpf("1e-25"),
              "coupled magnetic response")
        for e, j in ((0, 1), (1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            rev = solve(e*q, j*spin, k, z, r)
            check(all(v == e*j*w for v, w in zip(rev["coefficients"], data["coefficients"],
                                                  strict=True)), "reversal")
        residual = max(abs(read(data, *args, j*mp.pi/16, mp.pi/4)["maxwell_residual"])
                       for j in range(1, 16))
        check(residual < mp.mpf("1e-23"), "radial equation")
        return {
            "scope": "prescribed canonical profiles, first order in orientation, normal-frame current zero",
            "profiles": "Q=q sin^3 chi, Jc=spin sin^5 chi",
            "charge_and_total_angular_at_second_pole": ["0", "0"],
            "controls": {key: mp.nstr(val, 17) for key, val in zip(
                ("q", "spin", "kappa", "Z", "R"), args, strict=True)},
            "response": {key: mp.nstr(val, 17) for key, val in {
                "lambda": data["lambda"], "source": data["source"],
                "equatorial_a_without_feedback": change,
                "equatorial_a": vals["a"], "equatorial_angular": vals["total_angular"],
                "hemisphere_flux": vals["hemisphere_flux"], "equatorial_twist_derivative": vals["omega_derivative"],
                "E_dot_B_at_equator_theta_pi_over_3": vals["E_dot_B"],
                "series_error_bound_exact_arithmetic": data["error"], "max_sample_residual": residual,
            }.items()},
            "series_terms": 9, "charge_or_spin_reversal_flips_field": True,
            "stiffness_and_gravity_are_controls": True, "particle_profile_selected": False,
        }
