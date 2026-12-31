"""Independent checks of the fine-structure, winding and conversion calculations."""
from fractions import Fraction as Q
import json
import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.special import eval_legendre

from scripts import bhsm_capture as driver
from bhsm.systems import (capture_contact as cc, capture_phase as cp, capture_envelope as ce,
                          capture_transition as ct, capture_response as cr)
from bhsm.systems.circulation_stress import tensor
from bhsm.systems import capture_collision as collision


@pytest.fixture(scope="module")
def a():
    return driver.Linked(driver.load(driver.ROOT, "artifacts/systems/electron.json"), 5, 12, 144)


@pytest.fixture(scope="module")
def record():
    return json.loads((driver.ROOT/driver.OUTPUT).read_bytes())


def test_exact_monopole_and_transverse_inverses():
    y = cc.coordinate()
    f = 6*y**5
    v, a, b = cc.potentials()
    def zero(p):
        return all(x == 0 for x in p.coef)
    assert cc.integral(v) == 0 and zero((-4*y*(1-y)*v.deriv()).deriv()-f+1)
    assert zero((-4*(1-y)*(y*a).deriv()).deriv()-f)
    assert zero((-4*y*((1-y)*b).deriv()).deriv()-f)


def test_contact_slopes_and_density(a):
    e, b, w, q = cc.interaction(a.mu)
    assert all(isinstance(v, Q) for p in [e, *b, *w, q] for v in p.coef)
    assert cc.at(q, 0) == Q(31, 32) and cc.at(q, 1) == 0
    assert cc.at(w[0], 0) == cc.at(w[1], 0) < 0
    assert cc.at(e, 1) == cc.at(b[0], 1) == 0 and cc.at(b[1], 1) > 0
    assert min(w[0].coef[1:]) > 0 > max(w[1].coef[1:])


@pytest.mark.parametrize("align", [0, .17, .5, .84, 1])
def test_direct_cross_terms_and_overlap(a, align):
    # Independent field inversion in Jacobi modes and direct integration over the relative angle.
    y, z, w = a.y, 1-a.y, a.w
    f = 6*y**5
    k = np.arange(a.field_order)
    v = a.v[:, 1:]@((a.v[:, 1:].T@(w*f))/(4*k[1:]*(k[1:]+1)))
    def solve(p, weight):
        return p@((p.T@(w*weight*f))/(4*(k+1)**2))
    p, t = solve(a.p, y), solve(a.p[::-1], z)
    h = y*p+z*t
    cosine = np.cos(np.arange(23)*2*np.pi/23)
    mixed = 2*np.outer(np.sqrt(align*(1-align)*y*z), cosine)
    prob = 6*((align*y+(1-align)*z)[:, None]+mixed)**5
    cross = prob.mean(axis=1)
    c, co, counter, _ = cc.forms()
    assert abs(w@cross-1) < 1.e-11
    assert abs(c(align)-w@(v*cross)) < 1.e-11
    assert abs(counter(align)+w@(h*cross)) < 1.e-11
    work = (2*align-1)*h*cross-(t-p)*(mixed*prob).mean(axis=1)
    assert abs(co(align)-w@work) < 1.e-11


def test_log_coupling_derivative(record):
    def trial(change):
        b = driver.Linked(driver.load(driver.ROOT, "artifacts/systems/electron.json"), 5, 12, 144)
        b.lam *= np.exp(change)
        state, eigen, _ = b.solve()
        s = tensor(b, state, eigen)
        v, mag, _, _ = b.fields(state)
        y = b.y
        mean = 2*np.pi*(b.w@(y*mag+(1-y)*mag[::-1]))
        assert abs(mean-2*np.pi*b.lam/4*(2*b.w@(y*s["current1"]))) < 1.e-10
        return b.w@s["energy"]
    eps = .0001
    diff = (trial(eps)-trial(-eps))/(2*eps)
    assert abs(diff-record["results"]["contact"]["stationary_derivative_log_alpha"]) < 1.e-8


@pytest.mark.parametrize("period,shape", [(np.pi/4, "smooth"), (np.pi, "smooth"),
                                          (np.pi, "flat"), (2*np.pi, "smooth")])
def test_switch_work_by_independent_time_integration(a, period, shape):
    omega, j, energies = cp.source(a, a.solve()[0])
    # Follow both assembly and removal. Work is accumulated by an independent ODE.
    m = 6
    omega, j, energies = omega[:m], j[:m], energies[:m]
    residual = cp.residual(omega, energies, period, shape).sum()
    for start, sign in ((0, 1), (1, -1)):
        def rate(t, z):
            f, v = z[0], z[m+1:-1]
            acc = a.lam*f*j-omega**2*z[1:m+1]
            return np.r_[sign*cp.weight(t, period, shape), v, acc, f*(j@v)]
        initial = np.r_[start, start*a.lam*j/omega**2, np.zeros(m+1)]
        sol = solve_ivp(rate, (0., period), initial, method="DOP853", rtol=1.e-10, atol=1.e-14)
        assert sol.success
        last = sol.y[:, -1]
        assert abs(last[0]-(1-start)) < 1.e-10
        # At assembly the free residual energy is about the new equilibrium, not the raw field.
        eq = (1-start)*a.lam*j/omega**2
        offset = last[1:m+1]-eq
        ringing = (last[m+1:-1]@last[m+1:-1]+sum((omega*offset)**2))/(2*a.lam)
        assert abs(ringing-residual) < 1.e-11
        if start:
            assert abs(last[-1]-residual+energies.sum()) < 1.e-11
        else:
            expected = energies.sum()+residual-2*energies@cp.response(omega, period, shape).real
            assert abs(last[-1]-expected) < 1.e-11
            assert abs(last[1]/eq[0]-cp.loop_history(np.array([period]), period, shape)[0]) < 1.e-10


def test_perturbation_invisible_to_previous_moments(a):
    assert max(abs(ce.static_change(.351))) < 1.e-12
    assert np.max(abs(ce.response_change(a, 40))) < 1.e-10
    x, w = np.polynomial.legendre.leggauss(32)
    p = (1+x)/2
    assert abs(w@(p*eval_legendre(14, p))/2-33/32768) < 1.e-13


def test_disagreement_by_direct_ray_geometry():
    # Compare two projected circle determinants using an independent uniform sky average.
    rng = np.random.default_rng(602)
    ray = rng.normal(size=(60000, 4, 2))
    x = ray[:, :, 0]
    x /= np.linalg.norm(x, axis=1)[:, None]
    v = ray[:, :, 1]
    v -= x*(x*v).sum(axis=1)[:, None]
    z, u = x[:, ::2]+1j*x[:, 1::2], v[:, ::2]+1j*v[:, 1::2]
    def sense(p, r):
        return np.sign((p.conj()*r).imag)
    a = sense(z[:, 1], u[:, 1])
    for t in (0., .25, .75, 1.):
        c, s = np.sqrt(t), np.sqrt(1-t)
        def other(q, together):
            component = q[:, 0].conj() if together else q[:, 0]
            return c*q[:, 1]-s*component
        for flag, expected in zip((True, False), ce.disagreement(t)):
            b = sense(other(z, flag), other(u, flag))*(1 if flag else -1)
            assert abs(np.mean(a != b)-expected) < .008


def test_reference_spectrum(record):
    p = record["results"]["precursor"]
    w = p["negative_weight"]
    u = np.sqrt([1-w, w, 0, 0])
    v = np.sqrt([0, 0, 1-w, w])
    state = np.diag([0, 1, 1, 0])+np.outer(u, u)-np.outer(v, v)
    a = np.sqrt(w)
    np.testing.assert_allclose(np.linalg.eigvalsh(state), [-a, a, 1-a, 1+a])
    assert p["equal_density_energy_floor"] > 13.75 and p["unit_clock_minimum_cycles_for_one_orbital"] > 560


def test_free_and_aligned_transition_currents(a):
    sig, b, size = ct.spectrum(a, a.seed, a.energy)
    assert list(sig[:2]) == [-10, 12]
    assert abs(size-36*(a.mu/a.energy)**2/2772) < 1.e-21
    for co, factor in [(True, 504), (False, 252)]:
        modes, c = ct.endpoint(a, co)
        assert abs((c@c)/size-factor) < 1.e-9
        assert np.all(modes % 2 == 0)
    assert max(abs(b[2:])) < 1.e-14
    np.testing.assert_allclose(ct.coupling(.004, sig, b)*2, ct.coupling(.016, sig, b))


def test_sky_residues_direct_geodesic_integral(a):
    # Choose a representative phase on each complete path with y maximal at t=0.
    x, w = np.polynomial.legendre.leggauss(27)
    p, m = np.meshgrid(x, x)
    t = np.exp(2j*np.pi*np.arange(36)/36)
    def axis(q, sign):
        return (np.sqrt((1+p)*(1+q))[..., None]*t
                +sign*np.sqrt((1-p)*(1-q))[..., None]*t.conj())/2
    z1, z2 = axis(m, 1), axis(-m, -1)
    assert np.max(abs(abs(z1)**2+abs(z2)**2-1)) < 1.e-12
    shape = np.sqrt(2772)*(z1*z2.conj())**5
    fft = np.fft.fft(shape, axis=-1)/len(t)
    d = cr.Contact(a)
    for k, b in zip(d.k.astype(int), d.B):
        moment = w@(abs(fft[..., k])**2)@w/4
        assert abs(moment-1/11) < 1.e-12
        assert abs(4*(1.5/d.gamma)*k*moment-b) < 1.e-8


def test_clock_constraint_and_quadratic_invariants(a):
    d = cr.Contact(a)
    v = np.random.default_rng(84).normal(size=15)
    dz = d.A@v
    assert abs(d.u@dz[5:]-d.y@v[5:]) < 1.e-13
    lhs = d.b*d.y@dz[5:]
    rhs = d.K*d.u@v[5:]+d.D*d.clock(v)-d.mass*v[0]
    assert abs(lhs-rhs) < 1.e-10
    np.testing.assert_allclose(d.independent_energy(), d.H, atol=1.e-12)
    assert min(np.linalg.eigvalsh(d.H)) > 1.9
    for t in (1., np.pi, 12.5, 50.):
        flow = expm(-1j*t*d.A)
        for form in [d.H, d.G]:
            np.testing.assert_allclose(flow.T.conj()@form@flow, form, atol=1.e-10)
        assert np.linalg.norm(flow[1:, 0])**2 < d.energy_bound()[2]
        assert abs(flow[0, 2]-flow[2, 0]) < 1.e-15


def test_saved_limits_and_comparison(record):
    assert not any(record[key] for key in ("FULL_BHSM_COMPLETE", "physical_prediction",
                   "physical_alpha_derived", "physical_capture_derived", "physical_annihilation_derived"))
    assert record["inputs_sha256_lf"] == driver.INPUTS
    results = record["results"]
    assert results["transition"]["stationary"]["probability_bound_estimate"] < 4.e-14
    assert results["response"]["absolute_spectator_norm_squared_bound_estimate"] < 5.e-13
    assert results["reused"]["fourfold_growth"] > 0
    assert results["envelope"]["disagreement_change"] > .02


def test_collision_characteristics_and_domain():
    s = np.linspace(-7, 7, 1701)
    t = -.46
    for sense in (True, False):
        left, right = collision.tangents(s, t, sense)
        tangent, velocity = .5*(left+right), .5*(right-left)
        assert max(abs(np.sum(tangent*velocity, axis=0))) < 1.e-12
        assert max(abs(np.sum(tangent**2+velocity**2, axis=0)-1)) < 1.e-12
        eps = 1.e-5
        def gradient(x, time, sign):
            a, b = collision.tangents(x, time, sense)
            return (b+sign*a)/2
        dtt = gradient(s, t+eps, -1)-gradient(s, t-eps, -1)
        dss = gradient(s+eps, t, 1)-gradient(s-eps, t, 1)
        assert np.max(abs(dtt-dss))/(2*eps) < 1.e-8
    assert collision.area(0., 0.) < 1.e-25
    assert collision.area(0., 0., False) == 1.


def test_budget_before_contact_by_direct_spatial_integral():
    from scipy.integrate import simpson
    s = np.linspace(-10, 10, 20001)
    for sense in (True, False):
        a, b = collision.tangents(s, -5., sense)
        energy = simpson(1-.5*(a+b)[0], x=s)
        momentum = simpson(.5*(b-a), x=s)
        assert abs(energy-collision.budget()) < 1.e-10
        assert np.linalg.norm(momentum) < 1.e-10


def test_concentration_and_invariant_energy():
    energy, p, length, mass, excess = collision.incoming(.002)
    assert abs(length/(np.pi*.002**3)-1) < 1.e-5
    assert abs(mass/length-3/np.sqrt(5)) < 1.e-5
    assert 0 < excess < length < mass < p < energy
    with pytest.raises(ValueError):
        collision.incoming(0.)


def test_registered_stiffness_and_event_scope(record):
    event = record["results"]["collision"]
    law = driver.load(driver.ROOT, driver.INTERFACE)
    assert law["FSC"]["primitive"] == "positive symbolic alpha_FSC"
    assert not event["physical_seed_break_derived"]
    assert not event["outgoing_partition_selected"]
    assert event["central_patch_at_tenth"]["energy_per_arclength_ratio"] > 64
