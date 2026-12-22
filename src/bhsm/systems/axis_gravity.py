"""Conditional local axisymmetric Einstein comparison, with no coefficient selection.

A,C are the positive transverse and axial length scales of the spatial metric.
h,k are proper-time logarithmic rates. Supply *total orthonormal densities*,
with Pt for either transverse direction and Pl for the axis. Numerical evolution
may continue these expressions to complex variations about a regular real base.
"""
from fractions import Fraction as Q


def spatial_ricci(A, C):
    """One transverse component and the axial component in the unit frame."""
    q = (C/(A*A))**2
    return 4/(A*A)-2*q, 2*q


def constraint(A, C, h, k, rho, kappa, cosmological=0):
    """Hamiltonian residual G00 - Lambda - kappa*rho."""
    return h*h+2*h*k+4/(A*A)-(C/(A*A))**2-kappa*rho-cosmological


def rhs(A, C, h, k, rho, Pt, Pl, kappa, cosmological=0):
    """Return dh/dt, dk/dt from the two spatial Einstein equations.

    rho enters the separate Hamiltonian constraint. The evolution uses G_ii
    directly, with no projection of the constraint residual onto the source.
    """
    q = (C/(A*A))**2
    dh = (cosmological-kappa*Pl-3*h*h-4/(A*A)+3*q)/2
    dk = cosmological-kappa*Pt-dh-h*h-h*k-k*k-q
    return dh, dk


def round_stress(a, speed, current, coefficient):
    """V R (Pl - Pt) from a single homogeneous Maxwell mode and its Dirac source.

    a multiplies the fixed invariant one-form, speed is da/d(conformal time).
    The positive Maxwell coefficient includes the unit-sphere volume.
    """
    return -a*current-coefficient*(speed*speed+4*a*a)


def audit():
    """Exact dimensionless checks of shear, constraint transport and the round limit."""
    A, C, h, k = Q(2), Q(3), Q(1, 4), Q(-1, 8)
    kap, lam, Pt, Pl = Q(2), Q(1, 16), Q(1, 5), Q(-1, 10)
    rt, rl = spatial_ricci(A, C)
    # Obtain rho by an independent Gauss contraction of the curvature.
    theta = 2*h+k
    rho = ((2*rt+rl+theta**2-2*h*h-k*k)/2-lam)/kap
    dh, dk = rhs(A, C, h, k, rho, Pt, Pl, kap, lam)
    F = constraint(A, C, h, k, rho, kap, lam)
    shear_error = (dk-dh)+theta*(k-h)+(rl-rt)-kap*(Pl-Pt)
    # At the same geometry, deliberately perturb the density off the constraint.
    off = rho+Q(1, 7)
    residual = constraint(A, C, h, k, off, kap, lam)
    derivative = (2*(h+k)*dh+2*h*dk-8*h/A**2
                  -(2*k-4*h)*(C/A**2)**2
                  + kap*(2*h*(off+Pt)+k*(off+Pl)))
    round_dh, round_dk = rhs(Q(1), Q(1), 0, 0, 3, Q(1), Q(-1), 1)
    # The conformal oscillator forces a''=J/N at a field-free instant.
    current, coeff = Q(-2), Q(3)
    acceleration = current/coeff
    # Insert the quadratic launch polynomial. Remove the quartic term
    # from the resulting stress polynomial by two exact evaluations.
    unit = round_stress(acceleration/2, acceleration, current, coeff)
    twice = round_stress(2*acceleration, 2*acceleration, current, coeff)
    leading = (16*unit-twice)/12
    if (F or shear_error or not residual or derivative+theta*residual
            or round_dk-round_dh != -2 or leading != -3*current**2/(2*coeff)):
        raise ArithmeticError("axisymmetric gravity consistency check failed")
    return {
        "scope": "conditional local Einstein comparison, homogeneous dimensionless controls",
        "assumptions": ["two equal spatial axes", "no net momentum or off-diagonal stress",
                        "positive Maxwell coefficient for the single-mode round test"],
        "axis_input": list(map(str, (A, C, h, k, rho, Pt, Pl, kap, lam))),
        "axis_order": ["A", "C", "h", "k", "rho", "Pt", "Pl", "kappa", "Lambda"],
        "axis_rates": list(map(str, (dh, dk))),
        "constraint_residual": str(F), "shear_residual": str(shear_error),
        "off_constraint_residual": str(residual),
        "off_constraint_transport_error": str(derivative+theta*residual),
        "round_shear_rate_for_Pt_1_Pl_minus_1_kappa_1": str(round_dk-round_dh),
        "field_free_launch": {
            "current": str(current), "coefficient": str(coeff),
            "VR_pressure_difference_quadratic_coefficient": str(leading),
        },
        "physical_metric_selected": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
