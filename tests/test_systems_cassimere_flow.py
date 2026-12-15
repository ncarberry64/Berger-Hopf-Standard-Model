"""Independent spectrum, projection and cutoff checks for the Cassimere comparison."""
from fractions import Fraction as Q

import mpmath as mp
import pytest

from bhsm.systems import cassimere_flow as cf, compact_twist as ct


def test_generators_and_first_overlap():
    for n in range(1, 18):
        exact = sum(Q(m*m*(n-l+1)*(n+l+2), 4*(n+1)*(n+2))
                    for l in range(1, n+1) for m in range(-l, l+1))
        assert exact == cf.shell_weight(n)
    with mp.workdps(38):
        # y_1 = sin(x), y_2 = sin(x) cos(x), weight = sin²(x).
        def dot(k):
            return mp.quad(lambda x: mp.sin(x)**4*mp.cos(x)**k, [0, mp.pi])
        assert mp.almosteq(dot(2)/mp.sqrt(dot(0)*dot(2)), 1/mp.sqrt(6))
        # n=1 has just one nonzero real azimuthal pair. Count both signs once.
        assert mp.almosteq(cf.shell(1, 2, 0, 1),
                           cf.transition(cf.nu(1, 2), cf.nu(2, 2), 1/mp.sqrt(6)))


@pytest.mark.parametrize("dispersion", [0, 3])
def test_symplectic_frequencies_against_ground_state_shift(dispersion):
    with mp.workdps(55):
        a, b = (cf.nu(n, 2, dispersion) for n in (1, 2))
        # Hamiltonian of one cross-pair. Two copies give the full real sector.
        def vacuum(t):
            w = t*mp.mpf(".25")
            flow = mp.matrix([[0, w, 1, 0], [-w, 0, 0, 1],
                              [-a*a, 0, 0, w], [0, -b*b, -w, 0]])
            vals = mp.eig(flow, left=False, right=False)
            assert max(abs(mp.re(v)) for v in vals) < mp.mpf("1e-45")
            return sum(mp.im(v) for v in vals if mp.im(v) > 0)
        t = mp.mpf("1e-12")
        observed = (vacuum(t)+vacuum(-t)-2*(a+b))/(2*t*t)
        assert abs(observed-cf.transition(a, b, mp.mpf(".25"))) < mp.mpf("1e-24")
        assert cf.transition(a, a, 1) == 0


def test_inversion_and_coordinate_rotation():
    with mp.workdps(46):
        q, spin, k, z, r = map(mp.mpf, ("-1", ".5", "8", "16", "1"))
        def inversion(q, spin):
            coeffs = ct.solve(q, spin, k, z, r)["coefficients"]
            field, metric = cf.recover(coeffs, q, spin, k, z, r)
            assert abs(field-metric) < mp.mpf("1e-24")
            # Integrate the twist profile in u=cos(x) with an arbitrary additive constant.
            def omega(u):
                val = spin*u
                for j, v in enumerate(coeffs, 1):
                    val -= (2*q*v/3)*sum((-1)**h*mp.binomial(j-1, h)*u**(2*h+1)/(2*h+1)
                                         for h in range(j))
                return 13+3*k*val/(4*mp.pi*r**3)
            integral = mp.quad(lambda u: u*(1-u*u)**mp.mpf("1.5")*omega(u), [-1, 1])
            assert abs(metric-8*mp.sqrt(6)*integral/(3*mp.pi)) < mp.mpf("1e-38")
            return metric
        first = inversion(q, spin)
        assert first > 0 and first == inversion(-q, spin)
        assert first == -inversion(q, -spin)
        with pytest.raises(ValueError):
            cf.recover([], 0, spin, k, z, r)


def test_shell_asymptotics_without_counterterms():
    with mp.workdps(42):
        n = 10**9
        assert abs(cf.shell(n, 2, 0, 1)*576/(2*n)+1) < mp.mpf("1e-7")
        assert abs(cf.shell(n, 2, 4, 1)*144*2/4+1) < mp.mpf("1e-7")
