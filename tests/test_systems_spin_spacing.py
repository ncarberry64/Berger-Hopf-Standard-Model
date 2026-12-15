"""Independent field convolutions, spin trace and force curvature derivatives."""
import mpmath as mp
import pytest

from bhsm.systems import spin_spacing as ss


@pytest.mark.parametrize("a,b,d", [(1, 1, 0), (1, 2, 2), (2, 5, 3)])
def test_unequal_widths_direct_axial_transform(a, b, d):
    with mp.workdps(32):
        # Angular integral of the transverse projector, normalized to 1 at zero.
        def integrand(k):
            z = k*d
            ang = 3*(mp.sin(z)-z*mp.cos(z))/z**3 if z else 1
            return k**4*mp.exp(-(a+b)*k)*ang
        exact = 4*mp.mpf(a*b)**2/3*mp.quad(integrand, [0, 1, 5, mp.inf])
        axis = (0, 0, 1)
        assert ss.unequal((0, 0, d), axis, axis, a, b) == pytest.approx(float(exact))
        assert ss.unequal((0, 0, d), axis, axis, a, b, 1, -1) == 0


def test_zero_and_derivative_for_a_single_trace():
    with mp.workdps(32):
        a, b = ss.SITE_PM["mixed"]
        for decay in (a-b, a, a+b):
            node = ss.trace_node(720, decay)
            def trace(r):
                x = (r/node)**2
                return (1-x)/(1+x)**4
            assert float(mp.diff(trace, 720)/trace(mp.mpf(720))) == pytest.approx(-1/decay)
            assert trace(720) > 0 > trace(920)
        assert ss.trace_slope(1000) < 6
        assert ss.site_comparison()["missing_log_slope_at_least_given_positive_variable_gain"] > 4
        with pytest.raises(ValueError):
            ss.trace_slope(1)


@pytest.mark.parametrize("tau,bias", [(1, 0), (.6, .4), (3, 6)])
def test_two_spin_free_energy_derivatives(tau, bias):
    with mp.workdps(40):
        tau, bias = mp.mpf(tau), mp.mpf(bias)
        energy = mp.mpf("6.62607015e-34")*mp.mpf("28.9e9")
        kT = energy/tau
        def free(d, b):
            # Direct partition sum over the four energies. d is in pm.
            J = energy*mp.exp(-d/mp.mpf("64.6"))
            levels = [-3*J/4, J/4-b*kT, J/4, J/4+b*kT]
            return -kT*mp.log(sum(mp.exp(-e/kT) for e in levels))
        state = ss.thermal(28.9, 64.6, float(tau), float(bias))
        assert state["force_pN"] == pytest.approx(float(-mp.diff(free, (0, bias), (1, 0))*10**24))
        assert state["magnetic_stiffness_N_per_m"] == pytest.approx(
            float(mp.diff(free, (0, bias), (2, 0))*10**24))
        assert state["moment_fraction_slope_per_pm"] == pytest.approx(
            float(-mp.diff(free, (0, bias), (1, 1))/kT))


def test_endpoint_policy_and_no_physical_force_claim():
    rec = ss.audit()
    assert not rec["conditional_mechanics"]["force_measured"]
    assert not rec["actual_equilibrium_spacing_selected"]
    assert not rec["physical_electron_length_inferred"]
    assert float(rec["conditional_mechanics"]["thermal_zero_force"]["magnetic_stiffness_N_per_m"]) < 0
    assert float(rec["transfer"]["arithmetic_transfer"]["calculated_pm"]) == 67
    with pytest.raises(ValueError):
        ss.mechanical(1, 0)
