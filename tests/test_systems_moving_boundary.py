"""Independent momentum, susceptibility, launch and recovery checks."""
import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.special import eval_jacobi

from bhsm.systems import boundary_drag as drag, boundary_stream as beam
from bhsm.systems import boundary_recovery as rec, transfer_rays
from bhsm.systems.record_replay import assert_replay
from scripts import bhsm_moving_boundary as driver


@pytest.fixture(scope="module")
def data():
    return driver.audit()


@pytest.fixture(scope="module")
def bath():
    f, g = transfer_rays.stationary(driver.load(driver.ROOT, driver.ELECTRON))
    return f, g, drag.terminal(f, g)


@pytest.fixture(scope="module")
def small(bath):
    f, g, omega = bath
    return beam.system(f, g, 3), beam.source(f, g, omega, 3, 22)[1]


def test_record(data):
    # Source quadrature rounded to ten decimals can return either signed
    # zero for vanishing harmonics. Every nonzero sample must match exactly.
    def signed_zero(keys, value):
        if keys[:3] == ("results", "response", "source_cosines") and value == 0:
            return 0.

    assert_replay(driver.ROOT/driver.OUTPUT,
                  "6628b4d958361d5e2eb9440d516c821efd54069fb1a7bc51335576bd63255bc2",
                  driver.encode(data), driver.encode(driver.audit()), signed_zero)
    assert data["checkpoint"].startswith("8ecbcaae")
    assert not any(data[k] for k in ["physical_prediction", "formal_promotion",
                                     "FULL_BHSM_COMPLETE", "physical_seed_geometry_derived"])


def test_impulse_at_face_all_orders(bath, data):
    f, g, omega = bath
    x, w = np.polynomial.legendre.leggauss(42)
    y = ((1+x)/2)**2
    local = drag.local(f, g, y, omega)[0]
    rate = np.array(data["results"]["response"]["source_cosines"])
    for j in range(1, 10):
        direct = -np.sqrt(j+1)*((w*(1+x)/2*local)@eval_jacobi(j, 0, 1, 2*y-1))
        assert rate[j-1].sum() == pytest.approx(direct, abs=1.e-8)


def test_post_flight_direct_quadrature(bath, small):
    f, g, omega = bath
    _, rates = small
    y, u, v, vr, kick, w = beam.hit_grid(f, g, omega, 24)
    t = .847
    # Direct great circle in C^2, with both signs of the radial velocity.
    def moment(momentum, energy, sign):
        z1 = np.sqrt(y)*np.cos(t)+(sign*vr*np.sqrt(1-y)+1j*momentum/np.sqrt(y))*np.sin(t)/energy
        y1 = abs(z1)**2
        return np.sqrt(2)*(w@((3*y1-2)*momentum+(1-3*y1)*v))
    first = np.mean([moment(u+kick, 1+omega*kick, s)-moment(u, 1, s) for s in (-1, 1)])
    assert first == pytest.approx(rates[0]@np.cos(2*np.arange(4)*t), abs=1.e-10)


def test_no_motion_or_bias_from_isotropic_reference():
    class Even:
        @staticmethod
        def signed(u, v):
            return np.zeros_like(u+v)
    torque, forces = beam.source(Even(), 1.5, 0, 3, 18)
    assert abs(torque) < 1.e-14 and max(abs(forces.ravel())) < 1.e-13


def test_no_angular_velocity_fit(bath, data):
    f, g, _ = bath
    rotor = data["results"]["launch"]["illustrative"]
    inertia = rotor["inertia_per_fraction"]
    slope = data["results"]["drag"]["slope"]
    assert inertia == pytest.approx(-np.pi*slope)
    # Reintegrate from rest with fresh torque values instead of the interpolation.
    def rhs(t, y):
        return [drag.integrated(f, g, y[0], nodes=24, order=22)[0]/inertia]
    t = np.array(rotor["time_over_pi"])[::16]*np.pi
    result = solve_ivp(rhs, (0, t[-1]), [0.], t_eval=t, method="DOP853", rtol=3e-8, atol=2e-12)
    np.testing.assert_allclose(result.y[0]/bath[2], rotor["speed"][::16], atol=2e-7)
    assert abs(rotor["signal"][-1]-1) < 1.e-5


def test_controls_and_residual_energy(data):
    trial = data["results"]["response"]
    q = trial["recovery"]
    t = q["trace"]
    assert t["reversed"][0] == -1 and t["filling"][0] == 0
    assert abs(t["reversed"][-1]-1) < .001 and abs(t["filling"][-1]-1) < .001
    assert t["undamped"][-1] < 0 and q["remaining_energy_fraction"] < 3.e-7
    assert all(v["upper_per_mean"] < -2.1e-5 and v["fixed_pi"] < 0 for v in trial["orders"])
    assert q["reversed_cost"] == pytest.approx(4*q["sign_energy"])
    assert .015 < data["results"]["launch"]["relative_change"] < .017


def test_static_sign_with_nonexponential_ages(small):
    (a, h, o, k, read, f), rates = small
    bound = rec.lower_check((a, h, o, k, read, f), rates)
    for mean in [.53, 1., np.pi/2, 3.74]:
        # Uniform current ages in [0, 2*mean], with triangular survival.
        length = mean*2
        cols = [quad(lambda s: (1-s/length)*np.cos(2*m*s), 0, length)[0] for m in range(4)]
        compliance = (1-np.sinc(k*length/np.pi))/(k*k)
        actual = h.copy()
        actual[:len(k), :len(k)] += np.diag(1/compliance-k*k)
        src = rates@cols
        assert read@(a@src[:3]-o@np.linalg.solve(actual, f@src)) < mean*bound


def test_variable_replacement_rates(small):
    model, rates = small
    _, _, _, k, _, _ = model
    for rho in (.04, .41, 1.7):
        _, h, g = rec.matrices(model, rho)
        assert np.linalg.eigvalsh(h)[0] > 0 and max(np.linalg.eigvals(g).real) < 0
        direct = rates@(rho/(rho*rho+(2*np.arange(4))**2))
        assert rec.driven(model, direct, h)[1]*rho < -2.1e-5


def test_fixed_return_spectral_density():
    length = np.pi
    for k in (2, 4, 8):
        for nu in (.25, 1., 2., 2.3, 3., 4.2, 7.9, 8.):
            value = quad(lambda s: (1-s/length)*np.sin(k*s)*np.sin(nu*s)/k, 0, length)[0]
            expected = (length/(4*k) if k == nu else
                        2*nu*(1-np.cos(nu*length))/(length*(k*k-nu*nu)**2))
            assert value == pytest.approx(expected, abs=1.e-12)
            assert value >= -1.e-13


def test_reversal_time_integration_and_export(small):
    model, rates = small
    a, h, o, _, read, _ = model
    result = rec.recovery(model, rates, .84)
    p, stiffness, gen = rec.matrices(model, 1/np.pi)
    n = len(h)
    d = result["equilibrium"]
    v = np.linalg.solve(stiffness, o.T@read)
    initial = np.r_[-2*d*v/(read@o@v), np.zeros(n+1)]
    times = np.pi*np.array(result["trace"]["time_over_pi"])
    def evolve(t, y):
        return np.r_[gen@y[:-1], 2/np.pi*y[n:-1]@p@y[n:-1]]
    t = solve_ivp(evolve, (0, times[-1]), initial, method="DOP853", t_eval=times,
                  rtol=1e-10, atol=1.e-14)
    np.testing.assert_allclose(1+read@o@t.y[:n]/d, result["trace"]["reversed"], atol=1.e-7)
    np.testing.assert_allclose(1-t.y[-1]/result["reversed_cost"],
                               result["trace"]["relative_energy"], atol=1.e-7)
