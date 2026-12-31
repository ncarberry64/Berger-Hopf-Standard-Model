"""Independent checks of memory, contact work and passage by passage response."""
from math import pi

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.special import eval_jacobi

from bhsm.systems import transfer_band as b, transfer_gap as gap, transfer_rays
from bhsm.systems.spike_flow import velocity
from bhsm.systems.spike_period import response
from scripts import bhsm_pattern_transfer as driver


@pytest.fixture(scope="module")
def base():
    return driver.load(driver.ROOT, driver.SPIKES)["results"]["period"]["cases"]["passive"]


@pytest.fixture(scope="module")
def rays():
    return transfer_rays.stationary(driver.load(driver.ROOT, driver.ELECTRON))


def test_record():
    data = driver.audit()
    assert driver.encode(data) == (driver.ROOT/driver.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    assert data["checkpoint"].startswith("541cbe20")
    for key in ["physical_prediction", "formal_promotion", "correction_selected", "FULL_BHSM_COMPLETE"]:
        assert data[key] is False


def test_harmonic_transfer_norm(base):
    a, b0 = base["a"], base["b"]
    j = base["side_integral"]
    # On the positive axis x the harmonic primitive is a direct integral of the velocity.
    x = .36
    target = quad(lambda t: (velocity(t, a, b0, 1)-velocity(t, a, b0, 0)).real/(2*j),
                  x, 12, epsabs=2.e-14, epsrel=2.e-14)[0]
    k = np.arange(1, 56)
    s = np.convolve(*(np.polynomial.legendre.legvander(np.cos(pi*y), 54).ravel()
                      for y in [a, b0]))[:55]
    assert (2/j)*(s@(np.exp(-pi*k*x)/(pi*k))) == pytest.approx(target, abs=1.e-12)
    small, large = gap.memory(base, 64), gap.memory(base, 256)
    assert small["norm_lower"] < large["norm_lower"] < large["norm_upper"] < small["norm_upper"]
    assert .16169908 < large["norm_lower"] < large["coarse_upper"]


@pytest.mark.parametrize("length", [.125, .375, .65])
def test_detachment_and_pressure(length):
    k = pi/2
    # Direct contact-face integral from the joined field, y = length - u^2.
    def density(u):
        s = np.sin(k*(length-u*u))
        return 4*u*s/np.sqrt(np.sin(k*length)**2-s*s)

    g = gap.release(length)
    assert quad(density, 0, np.sqrt(length))[0] == pytest.approx(g, abs=1.e-10)
    values = []
    for a in np.linspace(.01, .99, 19)*(1-length):
        q = gap.state(a, length, -g)
        r = gap.state(1-length-a, length, g)
        assert 0 < q["q"] < 2 and q["force"] > 0
        assert q["q"]+r["q"] == pytest.approx(2.)
        assert q["force"] == pytest.approx(-r["force"])
        assert q["field"] == pytest.approx(r["field"])
        values.append(gap.threshold(a, length, response(a, a+length, period=0)))
    assert -g < values[0] < values[-1] < g and min(np.diff(values)) > 0


def test_fixed_charge_work():
    for a, g in [(.125, -.2), (.25, .35), (.5, -.7)]:
        s = gap.state(a, .375, g)
        diff = 2.e-6
        def deriv(i, j):
            def energy(t):
                return gap.state(a+i*t, .375, g+j*t)["potential"]
            return (energy(diff)-energy(-diff))/(2*diff)
        assert deriv(1, 0) == pytest.approx(-s["force"], abs=1.e-8)
        assert deriv(0, 1) == pytest.approx(s["q"], abs=1.e-8)


def test_passive_return():
    data = gap.window(1/32, 3/8)
    cap = data["equalized"]
    r = .5
    row = gap.cycle(data, r)
    assert row["mechanical"]+row["exported_at_contacts"] == pytest.approx(row["source"])
    lo, hi = -cap, cap
    for i in range(10):
        for target in [-cap, cap]:
            lo, hi = gap.contact(lo, target, r), gap.contact(hi, target, r)
        assert hi-lo == pytest.approx(2*cap*r**(2*i+2))
    assert lo < row["amplitude"] < hi
    with pytest.raises(ValueError):
        gap.cycle(data, data["steady_limit"]+.001)


def test_irregular_contacts():
    d, length = 1/32, 3/8
    rule = gap.window(d, length)
    cap = rule["equalized"]
    g = cap
    for i, r in enumerate([.43, 0., .42, .2, .13, .31, .03, .34]):
        sign = 2*(i % 2)-1
        g = gap.contact(g, sign*cap, r)
        assert rule["minimum"] < sign*g <= cap
        for y in np.linspace(d, 1-length-d, 8):
            assert gap.state(y, length, g)["force"]*sign < 0


def test_band_angular_integrals(rays):
    flux, gamma = rays
    pair, jac = b.band(flux)
    expected = b.moments(flux, pair, 3)
    u, v, w = b.rectangle(*pair, 64)
    first = 1.5/gamma-flux.signed(u, v)
    second = 1.5/gamma-flux.signed(-u, -v)
    diff = w*(second-first)
    np.testing.assert_allclose([(diff*u).sum(), (diff*v).sum()], [0., 0.], atol=1e-11)
    k1 = (u+v)*(3*(u-v)**2-1)/np.sqrt(2)
    assert (diff*k1).sum() == pytest.approx(expected[2])
    assert (diff*k1).sum() < -.069
    np.testing.assert_allclose(flux.signed(-v, -u), flux.signed(u, v), atol=1.e-12)
    h = 1.e-5
    for i, e in enumerate(np.eye(2)):
        np.testing.assert_allclose((b.moments(flux, pair+h*e)-b.moments(flux, pair-h*e))/(2*h),
                                   jac[:, i], atol=2e-6)


def test_actual_crossing_rate(rays):
    flux, _ = rays
    pair = b.band(flux)[0]
    series = b.passage(flux, pair, 5)
    u, v, wt = b.rectangle(*pair, 40)
    change = flux.signed(u, v)-flux.signed(-u, -v)
    # At the instant of redirection y=|L1|. No path averaging enters.
    for j, coeff in enumerate(series, 1):
        k = np.sqrt(j+1)*(u*eval_jacobi(j, 0, 1, 2*u-1)+v*eval_jacobi(j, 0, 1, 1-2*u))
        assert pi*coeff.sum().real == pytest.approx(np.sum(wt*change*k), abs=1.e-11)


@pytest.mark.parametrize("count", [1, 7])
def test_time_domain_and_work(rays, count):
    flux, gamma = rays
    pair = b.band(flux)[0]
    a, h, obs = b.modes(flux, gamma, 3, 38)
    rates = b.passage(flux, pair, 3)
    vals, trace = b.evaluate((a, h, obs), b.moments(flux, pair, 3)[2:], rates)
    n = len(h)
    k = np.arange(-3, 4)
    goal = np.pi*count

    def advance(t, state, on):
        q, v, j = state[:n], state[n:2*n], state[2*n:-1]
        change = (rates[:, k]@np.exp(2j*t*k)).real/count if on else np.zeros(3)
        return np.r_[v, -h@q-obs.T@j, change, (a@j+obs@q)@change]

    state = np.zeros(2*n+4)
    for t0, t1, on in [(0., goal, True), (goal, goal+4*pi, False)]:
        sol = solve_ivp(advance, [t0, t1], state, args=(on,), method="DOP853",
                        t_eval=np.linspace(t0, t1, 193), atol=1.e-14, rtol=1.e-11)
        assert sol.success
        state = sol.y[:, -1]
    key = "single" if count == 1 else "seven"
    assert state[-1] == pytest.approx(vals[key+"_work"], abs=1.e-13)
    q, v, j = state[:n], state[n:2*n], state[2*n:-1]
    assert ((v@v+q@h@q+j@a@j)/2+j@obs@q) == pytest.approx(state[-1], abs=1.e-13)
    shifts = a@sol.y[2*n:-1]+obs@sol.y[:n]
    read = np.array([-8*np.sqrt(2)/15, 8*np.sqrt(3)/35, 16/35])
    np.testing.assert_allclose(read@shifts*1.e6, trace[key], atol=1.e-6)


def test_irregular_magnitudes(rays):
    flux, gamma = rays
    pair = b.band(flux)[0]
    _, h, obs = b.modes(flux, gamma, 5, 38)
    nu, rot, z = b.expose(h, obs, b.passage(flux, pair, 5))
    weights = np.r_[np.arange(1, 8), np.arange(6, 0, -1)]/49
    d = np.sum(abs(np.diff(np.r_[0., weights, 0.])))/2
    assert d == pytest.approx(1/7)
    after = abs(b.visits(nu, z, weights))
    assert np.all(after <= abs(z)*np.minimum(1, d/abs(np.sin(nu*pi/2)))+1.e-13)


def test_jitter_with_unequal_strengths(rays):
    flux, gamma = rays
    pair = b.band(flux)[0]
    a, h, obs = b.modes(flux, gamma, 5, 40)
    rates = b.passage(flux, pair, 5)
    cols = b.moments(flux, pair, 5)[2:]
    values, _ = b.evaluate((a, h, obs), cols, rates)
    nu, rot, z = b.expose(h, obs, rates)
    r = np.array([-8*np.sqrt(2)/15, 8*np.sqrt(3)/35, 16/35, 0., 0.])
    d = (r@obs@rot)*z/nu
    weights = np.r_[np.arange(1, 13), np.arange(11, 0, -1)]/144
    times = 2.4+pi*(np.arange(len(weights))+.028*(-1.)**np.arange(len(weights)))
    combined = np.exp(1j*np.outer(nu, times))@weights
    floor = values["equilibrium"]-abs(combined*d).sum()
    assert floor >= b.floor(nu, d, values["equilibrium"], 1/12)-.028*pi*(abs(d)@nu) > 0
