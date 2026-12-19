"""Direct Dirac spin response in a weak, locally flat rest-packet comparison.

Electric and magnetic fields obey decaying Poisson boundary conditions. The
linearized metric is a second readout of the same source. No gravitationally
induced magnetic field is added to the direct tree response here.
"""
from fractions import Fraction as Q
from math import isqrt

from .phase_bounds import check, val


def magnetic_from_gradient(gradient, spin, mass):
    """B=(tr(D) I-D) S/m with D_ij=partial_j E_i and fixed spin."""
    m = val(mass)
    s = tuple(map(val, spin))
    d = [tuple(map(val, row)) for row in gradient]
    check(m > 0 and len(s) == len(d) == 3 and all(len(row) == 3 for row in d),
          "positive mass and three spatial axes required")
    check(all(d[i][j] == d[j][i] for i in range(3) for j in range(i)),
          "stationary electrostatic gradient required")
    trace = sum(d[i][i] for i in range(3))
    return tuple((trace*s[i]-sum(d[i][j]*s[j] for j in range(3)))/m for i in range(3))


def sample(width, radius):
    """Return N(<r), 4 pi n and 4 pi n' of a smooth normalized profile."""
    a, r = val(width), val(radius)
    check(a > 0 and r >= 0, "positive width and nonnegative radius")
    d = a*a+r*r
    h = Q(isqrt(d.numerator), isqrt(d.denominator))
    check(h*h == d, "choose a rational hypotenuse for this exact control")
    return (r/h)**3, 3*a*a/h**5, -15*a*a*r/h**7


def radial(radius, profile, *, q, mass, Z, kappa, spin):
    """Decaying solution for a radial packet with signed spin along +z.

    Fields, densities, metric and tidal coefficients are multiplied by 4 pi.
    Spherical components factor out cos(theta) radially, sin(theta) for
    polar and azimuthal components. The scalar E_r has no angle factor.
    """
    r, q, m, Z, k, s = map(val, (radius, q, mass, Z, kappa, spin))
    N, n, dn = map(val, profile)
    check(r > 0 and m > 0 and Z > 0 and k >= 0 and abs(s) <= Q(1, 2),
          "invalid radius, mass, couplings or spin")
    check(0 <= N <= 1 and n >= 0, "invalid probability reading")
    c = N/r**3
    e = q*r*c/Z
    return {
        "E_r": e, "E_r_prime": q*(n-2*c)/Z, "A_phi": s*e/m,
        "B_r": 2*q*s*c/(m*Z), "B_theta": q*s*(c-n)/(m*Z),
        "j_phi": -q*s*dn/m, "T0phi_upper": -s*dn/2,
        "omega": k*s*c, "tidal_radial": k*m*(n-2*c)/2,
        "tidal_tangential": k*m*c/2,
    }


def moment_from_axis(q, radius, electric, magnetic):
    """Signed direct dipole from radial fields on the north axis."""
    r, e = val(radius), val(electric)
    check(r > 0 and e != 0, "need a nonzero radial electric reading")
    return val(q)*r*val(magnetic)/(2*e)


def audit():
    """Two exact spatial controls at the same radius. All units are synthetic."""
    q, m, Z, k, s, r = -1, 8, 7, Q(1, 32), Q(1, 2), 12
    args = dict(q=q, mass=m, Z=Z, kappa=k, spin=s)
    rows = [radial(r, sample(a, r), **args) for a in (5, 9)]
    for row in rows:
        e, b = row["E_r"], row["B_r"]
        check(moment_from_axis(q, r, e, b) == q*s/m, "radial dipole")
        check(row["j_phi"] == 2*q*row["T0phi_upper"]/m, "spin circulation")
        check(row["omega"]*r == k*m*Z*row["A_phi"]/q, "linearized shift")
        tangential, normal = row["tidal_tangential"], row["tidal_radial"]
        D = ((tangential, 0, 0), (0, tangential, 0), (0, 0, normal))
        from_tide = magnetic_from_gradient(D, (0, 0, s), m)[2]*2*q/(k*m*Z)
        check(from_tide == b == 2*q*row["omega"]/(k*m*Z), "shared-source readout")
    flat = radial(r, sample(5, r), **{**args, "kappa": 0})
    check(flat["omega"] == flat["tidal_radial"] == 0 and
          flat["B_r"] == rows[0]["B_r"] != 0, "direct field in the flat limit")
    mixed = (rows[0]["B_r"]-rows[1]["B_r"])/2
    check(mixed != 0, "opposite local polarizations must remain distinguishable")
    return {
        "status": "conditional",
        "assumptions": [
            "one localized intrinsic charged Dirac leg, leading nonrelativistic order",
            "uniform spin per occupation, zero convection, weak fields, stationary source approximation",
            "common density for charge and rest energy, decaying flat spatial Green function",
            "independent linearized Einstein comparison, no electromagnetic stress feedback",
        ],
        "synthetic_inputs": {name: str(x) for name, x in {**args, "radius": r}.items()},
        "spatial_controls_times_4pi": [
            {"width": a, **{key: str(value) for key, value in row.items()}}
            for a, row in zip((5, 9), rows, strict=True)],
        "local_tree_g": 2, "recovered_axis_moment": str(q*s/m),
        "mixed_zero_total_spin_B_r_times_4pi": str(mixed),
        "direct_moment_needs_metric_perturbation": False,
        "metric_only_origin_demonstrated": False,
        "physical_electron_profile_selected": False,
        "physical_moment": None, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
