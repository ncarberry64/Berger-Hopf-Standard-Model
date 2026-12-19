"""Two spatial lifts, a local inverse Weyl test, and fixed-helicity deformations.

Coordinates are in units of the seed width L. All potentials below include
the signed charge, so the field is q L^2 B. No global parent reduction.
"""
from fractions import Fraction as Q
from math import comb, factorial

import sympy as sp

from .phase_bounds import check, val


def _sign(s):
    check(type(s) is int and s in (-1, 1), "orientation must be a sign")
    return s


def _sigma():
    return (sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1))


def lifts(xyz, hand=1):
    """U fixes the normalized spinor phase. W extends through infinity."""
    point = sp.Matrix(xyz)
    check(point.shape == (3, 1), "three coordinates required")
    scalar = point.dot(point)
    generator = sp.I*_sign(hand)*sum((v*m for v, m in zip(point, _sigma())), sp.zeros(2))
    return ((sp.eye(2)+generator)/sp.sqrt(1+scalar),
            ((1-scalar)*sp.eye(2)+2*generator)/(1+scalar))


def project(psi, jacobian):
    """Invert the spatial equation at a nonzero two-spinor using its first jet.

    Columns of jacobian are real-coordinate derivatives of psi. A nonzero
    divergence is returned for incompatible data, never as an admissible field.
    """
    z, dz = sp.Matrix(psi), sp.Matrix(jacobian)
    check(z.shape == (2, 1) and dz.shape == (2, 3), "two-spinor and three derivatives")
    density = sp.simplify((z.H*z)[0])
    check(density != 0, "inverse needs a nonzero spinor")
    beta = z.H*dz
    berry = ((beta-beta.conjugate()).T/(2*sp.I*density)).applyfunc(sp.simplify)
    d_spin = sp.Matrix.vstack(*(z.H*m*dz for m in _sigma()))
    d_spin += d_spin.conjugate()
    curl = sp.Matrix([d_spin[k, j]-d_spin[j, k] for j, k in [(1, 2), (2, 0), (0, 1)]])
    return berry, (berry+curl/(2*density)).applyfunc(sp.simplify), sp.simplify(d_spin.trace())


def profile(xyz, t=0, hand=1, spin=1):
    """Explicit deformed field, in a fixed representative on the flat chart."""
    h, s = _sign(hand), _sign(spin)
    x, y, z = map(sp.sympify, xyz)
    radial = x*x+y*y
    d = 1+radial+z*z
    n = s*sp.Matrix([2*(x*z-h*y), 2*(y*z+h*x), 1-radial+z*z])/d
    a = s*sp.Matrix([-y, x, h])/d
    alpha = 2*h*n/d
    eta = 1-8*radial/d**2
    grad = 32*radial*sp.Matrix([x, y, z])/d**3-16*sp.Matrix([x, y, 0])/d**2
    correction = grad.cross(n)
    return {"axis": n, "berry": a, "hopf": alpha, "eta": eta, "K": correction,
            "qA": 3*alpha/2+t*correction, "qB": 4*(3+8*t*eta)*n/d**2}


def _radial(p, j):
    """Integral (x²+y²)^j / (1+r²)^p in units of pi² by the beta integral."""
    n = p-j-2
    check(n >= 0 and j >= 0, "nonintegrable moment")
    return Q(factorial(j)*factorial(2*n), 4**n*factorial(n)*factorial(p-1))


def moment(power, order):
    """Integral of Omega^power eta^order divided by pi² in the flat chart."""
    check(type(power) is int and power >= 2 and type(order) is int and order >= 0,
          "integrable integer moment required")
    return 2**power*sum(comb(order, j)*(-8)**j*_radial(power+2*j, j)
                        for j in range(order+1))


def invariants(t, hand=1):
    """Exact integrals for real rational dressing t. Spin reversal cancels out."""
    t, h = val(t), _sign(hand)
    strength = 3-8*abs(t)
    energy = (9*moment(4, 0)+48*t*moment(4, 1)+64*t*t*moment(4, 2))/2
    return {
        "t": str(t),
        "hand": h,
        "chart_berry_over_4pi2": str(h*_radial(2, 0)/2),
        "compact_hopf_over_4pi2": str(h*moment(3, 0)/2),
        "qA_helicity_over_4pi2": str(Q(3*h, 8)*(3*moment(3, 0)+8*t*moment(3, 1))),
        "minimum_signed_field_over_Omega2": str(strength),
        "nowhere_zero_on_round_slice": strength > 0,
        "field_direction_reverses_across_null": strength < 0,
        "energy_times_Lq2_over_Zpi2": str(energy),
        "asymptotic_dipole": "0",
    }


def audit():
    """Record the local inverse, independent integral checks and domain limits."""
    x, y, z = sp.symbols("x y z", real=True)
    xyz = (x, y, z)
    u, w = lifts(xyz)
    check((u*u-w).applyfunc(sp.expand) == sp.zeros(2), "square of the chosen lift")
    site = {x: 1, y: -2, z: 3}
    row = profile(tuple(site.values()), t=Q(1, 4))
    psi = u[:, 0]/(1+x*x+y*y+z*z)
    point = psi.subs(site)
    # The logarithmic derivative of exp(t eta) adds t d(eta) to the first jet.
    eta = profile(xyz)["eta"]
    slope = (psi.jacobian(xyz)+psi*sp.Matrix([eta]).jacobian(xyz)/4).subs(site)
    berry, potential, divergence = project(point, slope)
    check(berry == row["berry"] and potential == row["qA"] and divergence == 0,
          "deformed spinor projection")
    rows = [invariants(t, h) for h in (1, -1) for t in (0, "1/4", "3/8", "1/2")]
    for item in rows:
        check(Q(item["qA_helicity_over_4pi2"]) == Q(9*item["hand"], 4),
              "helicity with both mixed terms and quadratic term")
        check(Q(item["energy_times_Lq2_over_Zpi2"]) == 9+Q(64, 3)*Q(item["t"])**2,
              "shape energy")
    return {
        "status": "conditional exact spatial inverse, held spinor and fixed chart",
        "assumptions": [
            "flat local Pauli block with signed charge included in the connection",
            "the squared lift uses the specified representative, not a general gauge prescription",
            "smooth real exponential dressing constant along the linked fibers",
            "helicities use orientation dx wedge dy wedge dz and a decaying representative",
        ],
        "fixed_seed": {"U_continuous_at_infinity": False, "W_at_infinity": "-I",
                       "qA_over_compact_connection": "3/2", "signed_fiber_phase": "-1"},
        "deformation": rows,
        "empirical_reference": None, "relative_error": None, "charge_derived": False,
        "global_parent_axis_selected": False, "self_support_derived": False,
        "physical_moment_derived": False, "physical_prediction": False,
    }
