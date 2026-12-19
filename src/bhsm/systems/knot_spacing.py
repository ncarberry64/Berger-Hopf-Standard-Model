"""Two translated copies of the saved flat magnetic Hopf seed.

Centres, axis orientations and spatial handedness are independent controls.
The overlap is Maxwell cross energy only. See docs/knot_spacing.md.
"""
from math import atan, isclose, isfinite, sqrt


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def _cross(a, b):
    x, y, z = a
    X, Y, Z = b
    return y*Z-z*Y, z*X-x*Z, x*Y-y*X


def _geometry(delta, *axes):
    if len(delta) != 3 or not all(map(isfinite, delta)):
        raise ValueError("three finite centre offsets required")
    for n in axes:
        if len(n) != 3 or not isclose(_dot(n, n), 1, rel_tol=1e-12):
            raise ValueError("three-dimensional unit axis required")
    return tuple(d/2 for d in delta)


def overlap(delta, n1, n2, hand1=1, hand2=1):
    """Return Z integral(B1.B2) in units 18 pi² Z/L. delta=(centre1-centre2)/L."""
    w = _geometry(delta, n1, n2)
    if hand1 not in (-1, 1) or hand2 not in (-1, 1):
        raise ValueError("handedness must be +1 or -1")
    if hand1 != hand2:
        return 0.0
    x = _dot(w, w)
    return ((1-2*x)*_dot(n1, n2)+3*_dot(w, n1)*_dot(w, n2)
            + hand1*(x-5)*_dot(n1, _cross(w, n2))/2)/(1+x)**4


def midpoint(delta, n):
    """Local antisymmetric spin weight / product of densities for equal seed axes.

    This is the Gram determinant of the normalized spin directions. The
    global two-orbital normalization is deliberately absent.
    """
    w = _geometry(delta, n)
    return 4*_dot(_cross(w, n), _cross(w, n))/(1+_dot(w, w))**2


def relaxed(d_over_L):
    """Smallest magnetic cross term over two independent axes, and electric factor.

    Units differ. Multiply by 18 pi² Z/L and 1/(4 pi² Z L) respectively
    at unit charge magnitude for the held profiles.
    """
    if not isfinite(d_over_L) or d_over_L < 0:
        raise ValueError("nonnegative finite separation required")
    u = d_over_L/2
    return -sqrt(1+u*u/4)/(1+u*u)**3, atan(u)/u if u else 1.0


def strain_response(stiffness, moment_slope):
    """d(strain)/dB at zero load, free minus clamped susceptibility in one mode."""
    if not (isfinite(stiffness) and stiffness > 0 and isfinite(moment_slope)):
        raise ValueError("positive relaxed stiffness and finite slope required")
    return moment_slope/stiffness, moment_slope**2/stiffness


def audit():
    z, x, y = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    rows = []
    for distance in (0, 1, 2, 4):
        delta = (0, 0, distance)
        axial = overlap(delta, z, z)
        transverse = overlap(delta, x, x)
        skew = overlap(delta, x, y)
        floor, electric = relaxed(distance)
        if not (isclose(floor**2, transverse**2+skew**2)
                and isclose(-floor, max(-floor, axial))
                and overlap(delta, x, y, hand2=-1) == 0):
            raise ValueError("orientation control")
        values = {
            "axial": axial, "transverse": transverse, "xy": skew,
            "trace_over_three": (axial+2*transverse)/3,
            "magnetic_free_axes": floor, "electric_like_charges": electric,
            "midpoint_transverse_spin_weight": midpoint(delta, x),
        }
        rows.append({"distance_over_L": distance,
                     **{key: format(float(v), ".13g") for key, v in values.items()}})
    return {
        "magnetic_unit": "18 pi^2 Z / L", "electric_unit": "1 / (4 pi^2 Z L)",
        "examples": rows, "clamped_equal_transverse_magnetic_minimum_d_over_L": "2",
        "stationary_under_independent_rotation_at_that_minimum": False,
        "opposite_spatial_hands_magnetic_overlap": "0",
        "relaxed_energy_derivative_ratio_at_coincidence": "69/8",
        "positive_distance_minimum_with_free_axes_in_held_field_energy": False,
        "trace_depends_on_bond_direction_at_fixed_distance": False,
        "same_branch_zero_load_strain_slope": "moment_strain_slope / stiffness",
        "free_minus_clamped_susceptibility": "moment_strain_slope^2 / stiffness",
    }
