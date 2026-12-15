"""Independent spin, field and curvature checks for the rest-packet control."""
from fractions import Fraction as Q
import json

import pytest
import sympy as sp
from sympy.physics.matrices import msigma

from bhsm.systems import spin_magnetism as sm


def test_pauli_reduction_for_a_tilted_spin_and_nonzero_phase_gradient():
    # Evaluate the four-component spatial current before the curl decomposition.
    sigma = tuple(msigma(i) for i in (1, 2, 3))
    chi = sp.Matrix([1+sp.I, 2])/sp.sqrt(6)
    u, m, q = 2, 11, -1
    du = sp.Matrix([3, 5, -1])
    phase = sp.Matrix([-2, 3, 5])
    small = sum(((u*phase[i]-sp.I*du[i])*sigma[i]*chi for i in range(3)),
                sp.zeros(2, 1))/(2*m)
    current = sp.Matrix([q*((u*chi).H*s*small+small.H*s*(u*chi))[0] for s in sigma])
    S = sp.Matrix([(chi.H*s*chi)[0]/2 for s in sigma])
    convection = u*u*phase
    spin_curl = (2*u*du).cross(S)
    momentum = (convection+m*current/q)/2
    assert (m*current/q-convection-spin_curl).applyfunc(sp.simplify).is_zero_matrix
    assert (momentum-convection-spin_curl/2).applyfunc(sp.simplify).is_zero_matrix
    assert not spin_curl.applyfunc(sp.simplify).is_zero_matrix


def test_nonradial_green_kernel_and_sign_reversal():
    # One Fourier coefficient of a nonradial density. Solve -Delta A = j/Z.
    k, S = sp.Matrix([2, -3, 6]), sp.Matrix([Q(1, 6), Q(1, 3), Q(-1, 3)])
    n, m, q, Z = sp.Rational(5, 13), 7, -1, 3
    D = (q*n/(Z*k.dot(k)))*k*k.T
    j = sp.I*q*n*k.cross(S)/m
    A = j/(Z*k.dot(k))
    B = sp.I*k.cross(A)
    assert k.dot(B) == 0 and k.dot(A) == 0 and sp.I*Z*k.cross(B) == j
    gradient = [[Q(x) for x in row] for row in D.tolist()]
    spin = tuple(Q(x) for x in S)
    assert sm.magnetic_from_gradient(gradient, spin, m) == tuple(B)
    assert sm.magnetic_from_gradient(gradient, [-x for x in spin], m) == tuple(-B)
    gradient[1][2] += 1
    with pytest.raises(ValueError, match="electrostatic"):
        sm.magnetic_from_gradient(gradient, spin, m)


def test_radial_normalization_and_first_moments():
    r = sp.Symbol("r", positive=True)
    a = 5
    n = 3*a**2/(r*r+a*a)**sp.Rational(5, 2)  # Includes 4 pi.
    assert sp.integrate(n*r**2, (r, 0, sp.oo)) == 1
    # Angular factor of sin²(theta) averaged over the sphere is 2/3.
    spin, q, m = sp.Rational(1, 2), -1, 8
    curl_integral = -sp.Rational(2, 3)*spin*sp.integrate(n.diff(r)*r**3, (r, 0, sp.oo))
    assert curl_integral/2 == spin
    assert q*curl_integral/(2*m) == q*spin/m


@pytest.mark.parametrize("width", [5, 9])
def test_poisson_equations_and_angular_shift(width):
    # azimuthal vector A_phi = r sin(theta) f(r), shift h0phi = -r² sin²(theta) omega
    r = sp.Symbol("r", positive=True)
    q, m, Z, k, s = -1, 8, 7, Q(1, 32), Q(1, 2)
    row = sm.radial(12, sm.sample(width, 12), q=q, mass=m, Z=Z, kappa=k, spin=s)
    d = sp.sqrt(r**2+width**2)
    potential = q/(Z*d)
    gravitational = -sp.Rational(k)*m/(2*d)
    f = sp.Rational(q*s)/(m*Z*d**3)
    omega = k*s/d**3
    laplace = lambda t: t.diff(r, 2)+4*t.diff(r)/r
    def at(t):
        return Q(t.subs(r, 12))
    assert at(-potential.diff(r)) == row["E_r"]
    assert at(-potential.diff(r, 2)) == row["E_r_prime"]
    assert at(2*f) == row["B_r"]
    assert at(-2*f-r*f.diff(r)) == row["B_theta"]
    assert at(-Z*r*laplace(f)) == row["j_phi"]
    assert at(-r*laplace(omega)) == 2*k*row["T0phi_upper"]
    assert at(gravitational.diff(r, 2)) == row["tidal_radial"]
    assert at(gravitational.diff(r)/r) == row["tidal_tangential"]
    # H_rr = R_0r(theta)(phi) on the positive axis from h0 directly.
    assert at(-omega.diff(r)) == at(-k*m*Z*f.diff(r)/q)


def test_alternate_profile_and_limits():
    # A uniform ball at r=3 within radius 6 gives a constant internal field.
    packed = (Q(1, 8), Q(3, 6**3), 0)
    a = sm.radial(3, packed, q=-1, mass=4, Z=2, kappa=0, spin=Q(1, 2))
    assert a["omega"] == a["T0phi_upper"] == a["j_phi"] == 0
    assert a["B_r"] == -a["B_theta"] != 0
    assert sm.moment_from_axis(-1, 3, a["E_r"], a["B_r"]) == Q(-1, 8)
    with pytest.raises(ValueError, match="electric"):
        sm.moment_from_axis(-1, 3, 0, 1)
    with pytest.raises(ValueError, match="spin"):
        sm.radial(3, packed, q=-1, mass=4, Z=2, kappa=1, spin=1)


def test_audit_scope_and_mixed_state():
    report = sm.audit()
    assert json.loads(json.dumps(report, sort_keys=True)) == sm.audit()
    assert report["recovered_axis_moment"] == "-1/16"
    assert Q(report["mixed_zero_total_spin_B_r_times_4pi"]) != 0
    assert report["physical_moment"] is None
    assert not any(report[k] for k in ("physical_prediction", "metric_only_origin_demonstrated",
                                       "direct_moment_needs_metric_perturbation",
                                       "physical_electron_profile_selected"))
