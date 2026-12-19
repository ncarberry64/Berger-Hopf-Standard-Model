"""The normal adjoint must vary both the numerator and its global normalization."""
import mpmath as mp
import pytest

from bhsm.systems import material_reaction as mr
from bhsm.systems import volume_source as vs


@pytest.mark.parametrize("reciprocal", [False, True])
def test_variation_of_normalized_carrier_and_material(reciprocal):
    with mp.workdps(46):
        # A nonconstant material metric perturbation. Integrate the perturbed
        # normalized cumulative distribution independently before differentiating.
        rule = mr.rule(36)
        end = mp.pi/2
        def integrate(g, upper=end):
            return mr.integral(g, rule, upper)

        def base(x):
            return mr.material(x)[0] if reciprocal else 2*(1-mp.sin(x))/(mp.pi-2)

        def value(x):
            return 2+mp.sin(x)**2

        def energy(t):
            def tau(x):
                return mr.material(x)[0]*mp.exp(t*mp.cos(2*x))
            norm = integrate(tau)

            def local(x):
                sigma = -integrate(tau, x)/(2*norm)
                return base(x)*mp.exp(t*mp.cos(2*x))*(1-4*sigma**2)**2
            return integrate(lambda x: local(x)*value(x))/integrate(local)

        norm = integrate(lambda x: base(x)*vs.localization(x)**2)
        mean = energy(0)
        def pressure(x):
            return base(x)*vs.localization(x)**2*(mean-value(x))/norm

        def source(x):
            return 16*mr.material(x)[2]*pressure(x)/vs.localization(x)
        center = integrate(lambda x: (1-mr.material(x)[1])*source(x))

        def result(x):
            added, eta = mr.adjoint(x, center, integrate(source, x))
            assert abs(eta+4*mp.tan(x)*added) < mp.mpf("1e-40")
            return -(added+pressure(x))*mp.cos(2*x)

        h = mp.mpf("1e-15")
        actual = (energy(h)-energy(-h))/(2*h)
        predicted = integrate(result)
        assert abs(actual-predicted) < mp.mpf("1e-26")
        assert abs(actual+integrate(lambda x: pressure(x)*mp.cos(2*x))) > mp.mpf("0.01")


def test_label_law_and_pole_coefficient():
    with mp.workdps(43):
        row = mr.reciprocal_launch({"Pt": "1", "Pl": "1"})
        xi = mp.mpf(row["tail_moment"])
        assert xi > 0
        assert abs(mp.mpf(row["P_x_over_rho_squared_limit"])+4*xi/mp.pi) < mp.mpf("1e-18")
        # A local check of the rho² pressure law where the orbit volume is rho³.
        zeta = vs.carried_moments(reciprocal=True)[1][0]
        def q(x):
            return 3/zeta*mp.sin(x)*(vs.localization(x)/mp.cos(x))**2*15/8
        for rho in (mp.mpf("1e-3"), mp.mpf("1e-5")):
            x = mp.pi/2-rho
            p = mr.material(x)[0]*(mp.quad(q, [x, mp.pi/2])-xi)
            assert abs(p/rho**2+4*xi/mp.pi) < rho**2
