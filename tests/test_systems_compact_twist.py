"""Compact magnetic response in an independent polar basis and full flux units."""
from math import comb

import mpmath as mp
import pytest

from bhsm.systems import compact_twist


def _spectral(lam, source, count=14):
    """Galerkin solution for y=a/sin² in even C_n^(2)(x), x=cos(chi).

    The free equation is -(1-x²)y'' + 5xy' + 4y, eigenvalues (n+2)².
    Build multiplication by 1-x² with two applications of the x recurrence.
    """
    size = 2*count+1
    x = mp.matrix(size)
    for n in range(size):
        if n+1 < size:
            x[n+1, n] = mp.mpf(n+1)/(2*n+4)
        if n:
            x[n-1, n] = mp.mpf(n+3)/(2*n+4)
    potential = mp.eye(size)-x*x
    block = mp.matrix([[lam*potential[2*i, 2*j]+((2*j+2)**2 if i == j else 0)
                        for j in range(count)] for i in range(count)])
    rhs = mp.matrix([source*potential[2*i, 0] for i in range(count)])
    weights = mp.lu_solve(block, rhs)

    # Only the first omitted harmonic remains in the exact residual.
    # |C_n^(2)| <= C_n^(2)(1), and the zeroth order coefficient is >=4.
    remainder = abs(lam*potential[2*count, 2*count-2]*weights[count-1])*comb(2*count+3, 3)/4

    def evaluate(z):
        polynomials = [mp.mpf(1), 4*z]
        for n in range(1, 2*count-2):
            polynomials.append((2*(n+2)*z*polynomials[n]-(n+3)*polynomials[n-1])/(n+1))
        return mp.fdot(weights, polynomials[::2])

    return evaluate, remainder


def _reading(coefficients, x):
    return mp.polyval(coefficients[::-1], 1-x*x)


@pytest.mark.parametrize("charge, spin, Z, radius", [("-1", ".5", "16", "1"), ("2", "-.25", "4", "1")])
def test_regular_polar_solution_against_independent_spectrum(charge, spin, Z, radius):
    with mp.workdps(60):
        q, j, k, z, R = map(mp.mpf, (charge, spin, "8", Z, radius))
        lam = k*q*q/(8*mp.pi**2*z*R**2)
        forcing = 3*k*q*j/(16*mp.pi**2*z*R**2)
        expected, tail = _spectral(lam, forcing)
        for terms in (3, 9):
            row = compact_twist.solve(q, j, k, z, R, terms=terms)
            assert mp.almosteq(row["lambda"], lam)
            assert mp.almosteq(row["source"], forcing)
            assert 0 <= row["error"] < abs(forcing)
            for i in range(-12, 13):
                x = mp.mpf(i)/12
                result = _reading(row["coefficients"], x)
                assert abs(result-expected(x)) <= row["error"]+tail+mp.mpf("1e-50")
                assert result*forcing > 0


def test_mechanical_and_field_angular_momentum_on_both_caps():
    with mp.workdps(55):
        q, spin, k, z, R = map(mp.mpf, ("-1", ".5", "8", "16", ".99"))
        row = compact_twist.solve(q, spin, k, z, R)
        s, c = mp.sin, mp.cos

        def y(x):
            return _reading(row["coefficients"], c(x))

        def a(x):
            return s(x)**2*y(x)

        def flux(x):
            return q*s(x)**3

        def potential(x):
            return q*c(x)/(4*mp.pi*z*R)

        def mechanical(x):
            return 3*c(x)*(5*spin-2*q*y(x))/(8*mp.pi*R**5)

        def rotation_gradient(x):
            return -3*k*s(x)*(spin-2*q*y(x)/3)/(4*mp.pi*R**3)

        def total(x):
            return 8*mp.pi*R**5*s(x)**4*mechanical(x)/3-2*flux(x)*mp.diff(a, x)/3

        for x in (mp.pi/6, mp.pi/3, 2*mp.pi/3, 5*mp.pi/6):
            electric = -mp.diff(potential, x)/R
            assert mp.almosteq(4*mp.pi*z*R**2*s(x)**2*electric, flux(x))
            # Compute both local constraints, then the net angular momentum
            # by quadrature. The outer pole has zero total enclosed momentum.
            shift_term = mp.diff(lambda u: s(u)**4*rotation_gradient(u), x)
            assert mp.almosteq(shift_term, -3*k*total(x)/(4*mp.pi*R**3))
            field = z*(-mp.diff(a, x, 2)+2*y(x))/R
            residual = field+flux(x)*rotation_gradient(x)/(4*mp.pi)
            assert abs(residual) < mp.mpf("1e-22")
            theta = mp.pi/7
            reading = compact_twist.read(row, q, spin, k, z, R, x, theta)
            assert mp.almosteq(reading["omega_derivative"], rotation_gradient(x))
            assert mp.almosteq(reading["matter_momentum_coefficient"], mechanical(x))
            assert mp.almosteq(reading["Er"], electric)
            assert mp.almosteq(reading["Br"], 2*c(theta)*y(x)/R**2)
            assert mp.almosteq(reading["Btheta"], -s(theta)*mp.diff(a, x)/(R**2*s(x)))
            assert abs(reading["maxwell_residual"]-residual) < mp.mpf("1e-48")
        for upper in (mp.pi/2, mp.pi):
            net = mp.quad(total, [0, upper])
            target = spin*s(upper)**5-2*flux(upper)*a(upper)/3
            assert abs(net-target) < mp.mpf("1e-45")
        assert 0 < spin-2*q*a(mp.pi/2)/3 < spin


def test_smooth_flux_orientation_and_zero_controls():
    with mp.workdps(50):
        q, j, k, z, R = map(mp.mpf, ("-1", ".5", "8", "16", "1"))
        def observer(charge, spin, gravity, x):
            args = (charge, spin, gravity, z, R)
            return compact_twist.read(compact_twist.solve(*args), *args, x, mp.pi/3)

        x = mp.pi/4
        direct = observer(q, j, k, x)
        assert direct["E_dot_B"] > 0
        assert direct["hemisphere_flux"] < 0
        reverse_q = observer(-q, j, k, x)
        reverse_j = observer(q, -j, k, x)
        for key in ("Br", "Btheta", "hemisphere_flux"):
            assert reverse_q[key] == reverse_j[key] == -direct[key]
        assert reverse_q["omega_derivative"] == direct["omega_derivative"]
        assert reverse_j["omega_derivative"] == -direct["omega_derivative"]
        assert reverse_j["E_dot_B"] == -direct["E_dot_B"]
        assert reverse_q["E_dot_B"] == direct["E_dot_B"]
        for inputs in ((q, j, 0), (q, 0, k), (0, j, k)):
            empty = observer(*inputs, x)
            assert empty["Br"] == empty["Btheta"] == empty["hemisphere_flux"] == 0

        # At either polar origin the local magnetic vector has a finite limit.
        # The polar angular component reverses with the radial chart orientation.
        epsilon = mp.mpf("1e-14")
        north, south = observer(q, j, k, epsilon), observer(q, j, k, mp.pi-epsilon)
        assert abs(north["Br"]-south["Br"]) < mp.mpf("1e-36")
        assert abs(north["Btheta"]+south["Btheta"]) < mp.mpf("1e-36")
        assert abs(north["Btheta"]+mp.sqrt(3)*north["Br"]) < mp.mpf("1e-28")
        assert abs(north["electric_flux"]) <= epsilon**3
        assert abs(north["hemisphere_flux"]) < epsilon**2
