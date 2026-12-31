"""Charge orientation from unsigned phase data in the saved optical comparison."""
from fractions import Fraction as F
from math import factorial

import numpy as np

from .gap_metric import require


def resolve(rotation, parent, tol=1.e-11):
    """Signed occupation in any orthonormal basis of the two unsigned columns.

    Only saturating parent momentum identifies a unique answer. This checks
    floating point input near equality. The theorem requires exact equality.
    """
    b = np.asarray(rotation, dtype=complex)
    require(b.shape == (2, 2) and np.allclose(b, b.conj().T, rtol=0, atol=tol),
            "Hermitian compression")
    gap = np.diff(np.linalg.eigvalsh(b))[0]
    require(gap > tol and abs(abs(parent)-gap) <= tol and abs(parent) > tol,
            "parent does not saturate a nonzero angular gap")
    return (np.trace(b)*np.eye(2)-2*b)/parent


def matrices():
    """Return spin, mass and velocity matrices in the invariant frame."""
    x = np.array([[0., 1.], [1., 0.]])
    y = np.array([[0., -1j], [1j, 0.]])
    z = np.diag([1., -1.])
    spin = np.array([np.kron(np.eye(2), a) for a in (x, y, z)])
    t, mass = np.kron(z, np.eye(2)), np.kron(x, np.eye(2))
    return t, mass, spin, t@spin, np.kron(y, y)


def phase_test():
    """Check the differential-operator coefficients, including conjugating i."""
    t, mass, spin, alpha, c = matrices()
    unit = np.eye(4)
    generators = [unit, t, mass, *spin, *alpha, *(-1j*alpha)]
    signs = [1, -1, -1, *([-1]*3), *([1]*3), *([-1]*3)]
    for a, s in zip(generators, signs):
        require(np.array_equal(c@a.conj()@c.conj().T, s*a), "charge conjugation")
    for a, goal in zip([1.5*t, *alpha, mass, unit],
                       [3*spin[2], 0*unit, 0*unit, 2*unit, 0*unit, 2*alpha[2]]):
        require(np.array_equal(a@alpha[2]+alpha[2]@a, goal), "loop anticommutator")
    return dict(conjugation_coefficients=len(signs), anticommutator_coefficients=6)


def source(columns, occupation):
    """Density and the three frame currents in added-number convention."""
    alpha = matrices()[3]
    return np.einsum("...ia,ab,...jb,kji->...k", columns, occupation, columns.conj(),
                     np.array([np.eye(4), *alpha])).real


def free_control(n):
    """Independent free-column test, hiding both labels by a complex basis change."""
    x, w = np.polynomial.legendre.leggauss(n+2)
    y = .75+.25*x
    f, g = (n+1)*y**n, (n+1)*(1-y)**n
    # Massless free upper spin rows on the two mass legs, at zero azimuth.
    wave = np.zeros((len(y), 4, 2), complex)
    wave[:, 0, 0], wave[:, 2, 1] = np.sqrt(f), np.sqrt(g)
    b = np.diag([.5, n+.5])
    u = np.array([[1., 1j], [1j, 1.]])/np.sqrt(2.)
    hidden, rot = wave@u, u.conj().T@b@u
    d = resolve(rot, n)
    values = source(hidden, d)
    expected = np.column_stack([f-g, np.zeros((len(y), 2)), f+g])
    c = matrices()[-1]
    opposite = source(c@hidden.conj(), resolve(-rot.conj(), n))
    require(np.max(abs(values-expected)) < 1.e-12 and
            np.max(abs(opposite+values)) < 1.e-12 and
            np.max(abs(d-resolve(-rot, -n))) < 1.e-12, "unsigned free reconstruction")
    half = .25*w@values[:, 0]
    require(abs(half-(1.-2.**(-n))) < 1.e-12, "free half charge")
    return dict(power=n, free_child_charge_in_e=round(-half, 12),
                free_conjugate_charge_in_e=round(half, 12),
                complex_basis_and_axis_checks_below=1.e-12)


def _series_upper(x, step):
    """Positive rational series, step 1 for exp(x), 2 for cosh(sqrt(x))."""
    require(x >= 0 and step in (1, 2), "nonnegative argument")
    count = 12
    ratio = x/F(factorial(step*(count+1)), factorial(step*count))
    require(ratio < 1, "geometric remainder")
    return (sum(x**k/factorial(step*k) for k in range(count))
            + x**count/factorial(step*count)/(1-ratio))


def cycle_bound(order, mix):
    """Rational majorants for one continuous radial cycle, no solution samples."""
    n = 5
    m = 2*order+n+2
    require(order in (12, 16) and 0 <= mix <= F(1, 32), "saved radial domain")
    lam, mass, time = F(3167, 10**6), F(1, 2000), F(44, 7)
    harmonic = sum(F(1, k) for k in range(1, m+1))
    h, root_h, basis, root_six = F("4.254"), F("2.063"), F(56), F("2.45")
    require(harmonic < h < root_h**2 and 2*m*(m+1) < basis**2 and
            6 < root_six**2 and 1/(32*F("3.14159")**2) < lam, "field envelopes")
    w, z = F(".021"), F(".022")
    require(mass+3*lam*h/2 < w and (w/(1-w))**2 < z**2-z**4/4,
            "stationary isolated eigendirection")
    d0, a, b = F(".032"), F(".0135"), F(".0482")
    require(F(mix)**2 < d0**2-d0**4/4 and lam*h < a and
            2*lam*root_h*(root_six+z*basis) < b, "Duhamel constants")
    d = F(".074")
    require(d0*_series_upper(a*time, 1)*_series_upper(b*time**2, 2) < d,
            "whole interval comparison")
    r = z+d
    leak = (F(1, 8)+r)**2
    current = 1-2*r**2
    potential = a+basis*2*lam*root_h*time*d
    clock = F("6.5")-(2*order+13)*r**2-mass-potential
    require(clock > F("5.7") and potential < F(".355"), "phase advance")
    # For the separate, initially neutral release the transverse field starts at zero.
    initial = F(".256")
    drift = (mass+a/2)*time+root_six*lam*root_h*time**2/2
    require(F(6*2772, 504**2) < initial**2 and initial+drift < F(".618")
            and F(".618")+z == F(".64"), "overlap obstruction")
    return dict(order=order, angular_fields=m, max_launch_mix=float(mix),
                comparison_distance_upper=float(d), free_distance_upper=float(r),
                single_stream_hopf_lower=float(current), child_stream_hopf_lower=float(current-leak),
                single_stream_wrong_half_upper=float(leak), contrast_lower=float(1-2*leak),
                covariant_clock_magnitude_lower=5.7, angular_potential_upper=.355)
