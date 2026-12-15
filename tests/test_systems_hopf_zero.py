"""Independent round Weyl matrices, stereographic field and force checks."""
from fractions import Fraction as Q

import mpmath as mp
import numpy as np
import pytest
import sympy as sp

from bhsm.systems import hopf_zero as hopf


def pauli_block(n, t):
    """Construct R D from spin matrices without splitting into weight pairs."""
    x = np.array([[0, 1], [1, 0]])
    y = np.array([[0, -1j], [1j, 0]])
    z = np.diag([1, -1])
    k = np.arange(n)
    plus = np.diag(np.sqrt((k+1)*(n-k)), k=-1)
    jx, jy = (plus+plus.T)/2, (plus-plus.T)/(2j)
    jz = np.diag(np.arange(n+1)-n/2)
    orbital = np.kron(x, jx)+np.kron(y, jy)+np.kron(z, jz)
    return 1.5*np.eye(2*n+2)+2*orbital+float(t)*np.kron(z, np.eye(n+1))


def test_spectrum_and_zero_multiplicities_from_full_pauli_matrices():
    samples = [0, 1, Q(-16, 7), *(Q(sign*(2*n+3), 2) for n in range(9) for sign in (-1, 1))]
    for t in samples:
        multiplicity = 0
        for n in range(11):
            matrix = pauli_block(n, t)
            np.testing.assert_array_equal(matrix, matrix.conj().T)
            eig = np.linalg.eigvalsh(matrix)
            expected = list(map(float, hopf.edges(n, t)))
            for k in range(n):
                center, square = hopf.mixed(n, k, t)
                assert square >= 4*n
                expected.extend(float(center)+sign*np.sqrt(float(square)) for sign in (-1, 1))
            np.testing.assert_allclose(eig, sorted(expected), rtol=0, atol=3e-13)
            # The unused SU(2) factor has spin n/2.
            multiplicity += (n+1)*np.count_nonzero(abs(eig) < 1e-12)
        assert multiplicity == hopf.kernel(t)
    assert [hopf.kernel(Q(k, 2)) for k in (1, 3, 5, 7, 9)] == [0, 1, 2, 3, 4]


def test_round_cost_and_abelian_helicity():
    for n in (0, 1, 2, 3, 17):
        row = hopf.crossing(n)
        r = Q(7, 5)
        t = Q(row["abs_connection"])
        volume_over_pi_squared = 2*r**3
        potential, magnetic = t/r, 2*t/r**2
        assert Q(row["B_norm_times_R_squared"]) == magnetic*r**2
        assert Q(row["energy_times_R_over_Z_pi_squared"]) == volume_over_pi_squared*magnetic**2*r/2
        assert Q(row["abelian_helicity_over_4pi_squared"]) == volume_over_pi_squared*potential*magnetic/4


def test_flat_weyl_equation_and_full_curl():
    # Unit scale. Construct the spinor and connection in Cartesian coordinates.
    x, y, z = xyz = sp.symbols("x y z", real=True)
    sigma = [sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1)]
    d = 1+x*x+y*y+z*z
    psi = sp.Matrix([1+sp.I*z, -y+sp.I*x])/(sp.pi*d**sp.Rational(3, 2))
    direction = sp.Matrix([2*(x*z-y), 2*(y*z+x), 1-x*x-y*y+z*z])/d
    potential = 3*direction/d
    equation = sum((s*(-sp.I*psi.diff(q)-a*psi)
                    for s, q, a in zip(sigma, xyz, potential)), sp.zeros(2, 1))
    assert equation.applyfunc(sp.simplify) == sp.zeros(2, 1)
    assert sp.simplify((psi.conjugate().T*psi)[0]-1/(sp.pi*d)**2) == 0

    def curl(v):
        return sp.Matrix([v[k].diff(xyz[j])-v[j].diff(xyz[k])
                          for j, k in ((1, 2), (2, 0), (0, 1))])

    magnetic = curl(potential).applyfunc(sp.factor)
    assert (magnetic-12*direction/d**2).applyfunc(sp.simplify) == sp.zeros(3, 1)
    grad_log_scale = -2*sp.Matrix(xyz)/d
    required = curl(magnetic)-grad_log_scale.cross(magnetic)-4*magnetic/d
    assert required.applyfunc(sp.simplify) == sp.zeros(3, 1)
    # Away from the axis the perpendicular current cannot be dropped.
    assert grad_log_scale.cross(magnetic).subs({x: 1, y: 0, z: 0}) != sp.zeros(3, 1)
    row = hopf.flat_profile(1, 1)
    assert row["magnetic_norm"] == 3 and row["parallel_curl_over_B"] == 2


@pytest.mark.parametrize("scale", [".25", "1", "3.125"])
def test_flat_space_normalization_energy_and_gradient_peaks(scale):
    with mp.workdps(46):
        length = mp.mpf(scale)

        def integral(name):
            return 4*mp.pi*mp.quad(lambda r: r*r*hopf.flat_profile(r, length)[name],
                                   [0, length, mp.inf])

        assert abs(integral("unit_spinor_density")-1) < mp.mpf("1e-40")
        assert abs(length*integral("energy_density_over_Z")/mp.pi**2-9) < mp.mpf("1e-40")
        for key, divisor in (("magnetic_norm", mp.sqrt(5)), ("energy_density_over_Z", 3)):
            def field(r):
                return hopf.flat_profile(r, length)[key]

            peak = length/divisor
            assert abs(mp.diff(field, peak, 2)) < mp.mpf("1e-35")
            assert mp.diff(field, peak) < 0 < mp.diff(field, peak, 3)


@pytest.mark.parametrize("mass, coefficient, pairs", [(".00044", "16", 1), ("1.2", ".04", 3)])
def test_local_stationary_response_from_total_energy(mass, coefficient, pairs):
    with mp.workdps(46):
        mass, coefficient = map(mp.mpf, (mass, coefficient))
        threshold = -mp.mpf("1.5")
        row = hopf.local_response(mass, coefficient, pairs)

        def matter(t):
            return 2*pairs*mp.hypot(mass, t-threshold)

        def energy(t):
            return matter(t)+coefficient*mp.pi**2*(2*t)**2

        root = row["t"]
        assert threshold < root < 0
        assert abs(mp.diff(energy, root)) < mp.mpf("1e-39")
        assert mp.diff(energy, root, 2) > 0
        assert energy(root) < min(energy(threshold), energy(0))
        assert mp.almosteq(-mp.diff(matter, root), row["stationary_pair_current"])
        assert mp.diff(matter, threshold) == row["actual_current_at_threshold"] == 0
        assert mp.almosteq(abs(mp.diff(energy, threshold)), row["required_current_at_threshold"])
