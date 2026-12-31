"""Independent checks of path closure, traction and current across a section."""
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from math import cos, pi, sin, sqrt, ulp

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems.record_replay import assert_replay
from scripts import bhsm_spikes as study
from bhsm.systems import spike_contact as contact, spike_period, spike_skin
from bhsm.systems.redistribution_current import components
from bhsm.systems.spike_flow import velocity


def spike_error(keys, value):
    # The dimensionless quadratures have unit scales, including components
    # that vanish by symmetry. A central difference amplifies roundoff by 1/h.
    eps = np.finfo(float).eps
    if keys[0] != "results":
        return None
    section, field = keys[1:3]
    if (section, field) == ("period", "max_virtual_work_error") or (
            (section, field) == ("flow", "work") and keys[-1] in ("energy_da", "energy_db")):
        return 4*eps/1e-5
    if (section, field) == ("flow", "quarter_contours"):
        # Dividing the tip strength by each fixed radius also scales its
        # roundoff. The unit-width radius bracket is bisected 42 times.
        if keys[-1] == "intensity":
            return 16*ulp(value)
        if keys[-1] in ("min_radius_ratio", "max_radius_ratio", "max_relative_level_error"):
            return 2.**-42+4*eps
    if (section, field) in (("flow", "by_gap"), ("flow", "translation"), ("period", "cases")):
        # Prescribed fluxes and periods stay exact. A regular tip has
        # intensity proportional to the square of a vanishing difference.
        if field == "translation" and keys[-1] == "curvature":
            return 16*eps
        if field == "cases":
            if keys[-1] in ("gap_integral", "side_integral", "dperiod_dthrough"):
                return 16*eps
            if keys[-1] == "period" and keys[-2] in ("passive", "period_-1", "period_1"):
                return None
            if keys[-2:] == ("balanced_net_gap", "through"):
                return None
            if keys[-2:] in (("inner_regular", "inner_tip"), ("outer_regular", "outer_tip")):
                return (16*eps)**2
        if keys[-1] in ("C", "through", "around", "through_share", "excess_energy",
                        "inner_tip", "outer_tip", "period", "circulation_cost"):
            return 16*eps
    if section == "flow" and keys[-1] in ("max_flux_error", "max_quadrature_change",
                                         "tip_da", "tip_db"):
        return 16*eps
    if (section, field) == ("skin", "arcs") and (
            keys[-2] == "resultant" or keys[-1] in ("scaled_normal_mean", "scaled_normal_min",
                                                    "scaled_normal_max", "scaled_shear_peak")):
        # In velocity(), sinh(K*z)**2 cancels the squared sine at each
        # tip. The remaining denominator factor scales with the arc radius.
        radius = (.02, .005, .00125)[keys[4]]
        return eps/radius
    if (section, field) == ("joint", "same_planar_cut") and keys[-1] in (
            "around_share_without_period", "through_share_without_period"):
        return 16*eps


def test_replay_rejects_mutations(tmp_path):
    path = tmp_path/"record.json"
    raw = study.encode(dict(formal_promotion=False, results=dict(flow=dict(max_flux_error=0.))))
    path.write_bytes(raw)
    digest = sha256(raw).hexdigest()
    close = study.encode(dict(formal_promotion=False, results=dict(flow=dict(max_flux_error=1e-16))))
    assert_replay(path, digest, close, close, spike_error)
    with pytest.raises(AssertionError, match="nondeterministic"):
        assert_replay(path, digest, raw, close, spike_error)
    for changed in (raw.replace(b"false", b"true"), raw.replace(b"false", b"0"),
                    raw.replace(b"0.0", b"1e-10"), raw.replace(b"max_flux_error", b"other")):
        with pytest.raises(AssertionError):
            assert_replay(path, digest, changed, changed, spike_error)
    path.write_bytes(close)
    with pytest.raises(AssertionError, match="changed artifact"):
        assert_replay(path, digest, close, close, spike_error)


def test_contour_replay_bounds(tmp_path):
    path = tmp_path/"contours.json"
    row = dict(reference_radius=.02, intensity=5.377680788916802,
               min_radius_ratio=.86, max_radius_ratio=1.2, max_relative_level_error=3e-13)

    def encode(**changes):
        return study.encode(dict(results=dict(flow=dict(quarter_contours=[row | changes]))))

    raw = encode()
    path.write_bytes(raw)
    digest = sha256(raw).hexdigest()
    # Two intensity ulps on Linux and one bisection step in the extrema.
    close = encode(intensity=5.377680788916804, min_radius_ratio=.86+2.**-42,
                   max_radius_ratio=1.2-2.**-42, max_relative_level_error=2.8e-13)
    assert_replay(path, digest, close, close, spike_error)
    for key, value in row.items():
        delta = ulp(value) if key == "reference_radius" else 1e-12
        changed = encode(**{key: value+delta})
        with pytest.raises(AssertionError, match=key):
            assert_replay(path, digest, changed, changed, spike_error)


def test_build_and_adverse_controls(tmp_path):
    a = study.audit()
    assert_replay(study.ROOT/study.OUTPUT,
                  "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
                  study.encode(a), study.encode(study.audit()), spike_error)
    assert not a["physical_electron_derived"] and not a["formal_promotion"]
    assert not a["results"]["joint"]["planar_flux_identified_as_charge"]
    source, _, closure = [study.load(study.ROOT, name) for name in study.INPUTS]
    altered = deepcopy(a["results"])
    altered["skin"]["tip_intensity_is_uniform_normal_pressure"] = True
    with pytest.raises(ValueError, match="feedback"):
        study.joint(source, closure, altered)
    for name in study.INPUTS:
        p = tmp_path/name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes((study.ROOT/name).read_bytes()+b" ")
        with pytest.raises(ValueError, match="changed spike input"):
            study.load(tmp_path, name)


@pytest.mark.parametrize("a,b,gamma", [(.25, .625, 1.), (.25, .625, -1.), (.21, .73, .47)])
def test_period_and_flux_by_independent_circuits(a, b, gamma):
    row = spike_period.response(a, b, period=gamma)
    c = row["C"]
    # A circle about the upper screen, separated from all other boundaries.
    z = (a+b)*.5j
    radius = .5*(b-a)+.1
    angle = np.arange(2048)*2*pi/2048
    arm = radius*np.exp(1j*angle)
    for center, sign in [(z, 1), (-z, -1)]:
        line = (velocity(center+arm, a, b, c)*1j*arm).mean()*2*pi
        assert line.real == pytest.approx(sign*gamma, abs=1.e-12)
        assert abs(line.imag) < 1.e-12
    for left, right, name in [(0, a, "through"), (b, 1., "around")]:
        current = quad(lambda y: velocity(1j*y, a, b, c).real, left, right,
                       epsabs=1.e-10, epsrel=1.e-10)[0]
        assert 2*current == pytest.approx(row[name], abs=2.e-9)
    solved = spike_period.response(a, b, through=row["through"])
    assert solved["period"] == pytest.approx(gamma)
    assert spike_period.difference(row) < 1.e-7


def test_energy_and_tip_choice():
    zero = spike_period.response(.25, .625, period=0.)
    minus, plus = [spike_period.response(.25, .625, period=g) for g in (-1., 1.)]
    assert minus["through"] < zero["through"] < plus["through"]
    assert minus["excess_energy"] == plus["excess_energy"] > zero["excess_energy"]
    row = spike_period.response(.25, .625, through=0.)
    assert abs(row["through"]) < 1.e-14
    assert row["C"] < sin(pi*.25/2)**2
    for bad in [(0., .625), (.5, .5)]:
        with pytest.raises(ValueError):
            spike_period.response(*bad, period=1.)
    with pytest.raises(ValueError):
        spike_period.response(.25, .625, period=1., through=1.)


def test_arc_traction_by_real_tensor_components():
    row = spike_period.response(.25, .625, period=-1.)
    data = spike_skin.arc(row, "outer", .01)
    t = (np.arange(1024)+.5)*2*pi/1024
    normal = np.array([np.cos(t), np.sin(t)])
    w = velocity(1j*.625+.01*np.exp(1j*t), .25, .625, row["C"])
    j = np.array([w.real, -w.imag])
    traction = normal*(j*j).sum(axis=0)/2-j*(j*normal).sum(axis=0)
    np.testing.assert_allclose(.01*2*pi*traction.mean(axis=1), data["resultant"], atol=2.e-13)
    assert abs((traction*normal).sum(axis=0).mean()) < 1.e-10
    assert data["resultant"][1] == pytest.approx(pi*row["outer_tip"])
    with pytest.raises(ValueError):
        spike_skin.arc(row, "outer", .4)


def test_loop_can_close_only_with_balanced_radius_of_curvature():
    t = np.arange(128)*2*pi/128
    for n in (1, 2, 4, 8):
        curvature_radius = 1+.5*np.cos(n*t)
        closure = (curvature_radius*np.exp(1j*t)).mean()
        if n == 1:
            assert abs(closure) > .2
            with pytest.raises(ValueError):
                spike_skin.shape_mode(1, .5)
        else:
            assert abs(closure) < 1.e-12
            mode = spike_skin.shape_mode(n, .5)
            h = 1+mode*np.cos(n*t)
            np.testing.assert_allclose(h-n*n*mode*np.cos(n*t), curvature_radius, atol=1.e-14)


@pytest.mark.parametrize("harmonic,amplitude", [(12, 0.), (12, .5), (15, -.43)])
def test_section_by_direct_normal_projection(harmonic, amplitude):
    mu, d = .000445, .9999999
    omega = sqrt(2.5**2+mu**2)-sqrt(1.5**2+mu**2)
    nodes, weights = np.polynomial.legendre.leggauss(12)
    for tau in (1/(4*harmonic), .364, 1.):
        _, _, _, _, (longitudinal, transverse) = components(tau, harmonic, amplitude, d)
        b = d*omega*sin(omega*tau)
        drive = d*2*pi*harmonic*sin(2*pi*harmonic*tau)
        for t in (0., .3, -.72):
            g = np.array([[sqrt(1-u*u), 0., -u] for u in nodes])*sqrt(1-t*t)
            v = g*np.array([1., 1., -1.])
            actual = longitudinal*g+transverse*(v-g/3)+4*b*v
            flux = weights@((actual*g).sum(axis=1)/sqrt(1-t*t))/2
            assert flux == pytest.approx(weights@contact.section(nodes, t, b, drive)/2,
                                         abs=2.e-12)
            if t == 0 and tau == 1.:
                assert flux-.00402 > 1.1179
            if t == 0 and tau == 1/(4*harmonic):
                assert flux+.00402 < -100.49


def test_shift_kernel_and_capacity():
    rng = np.random.default_rng(447)
    w = rng.normal(size=(500, 4))
    u, x, y, z = (w/np.linalg.norm(w, axis=1)[:, None]).T
    v = np.array([y, -x, u]).T
    g = np.array([y, -x, -u]).T
    h = v-g/3
    kernel = -z[:, None]*(h+4*g/3)-np.cross(g, h)
    p = x*x+y*y
    np.testing.assert_allclose((kernel**2).sum(axis=1), 4*p*(1-p), atol=2.e-15)
    assert quad(lambda q: 8*sqrt(q*(1-q)), 0, 1)[0] == pytest.approx(pi)
    assert contact.capacity(Q(1, 4)) == Q("401.96")
    with pytest.raises(ValueError):
        contact.capacity(0)
    with pytest.raises(ValueError):
        contact.demands(11, Q(".00402"))
    with pytest.raises(ValueError):
        contact.demands(12, Q(".005"))


def test_conserved_two_stream_stock_and_area_bound():
    n = 12
    omega_fast = 2*pi*n
    lower, upper = contact.inventory_bounds(n, Q(".00402"))
    def stock(t):
        return 4*sqrt(t*t+omega_fast**2*(1-t*t)/9)+4.01
    mean = quad(lambda theta: stock(cos(theta))*sin(theta)**2*2/pi, 0, pi,
                epsabs=1.e-11, epsrel=1.e-11)[0]
    assert 85.30 < float(lower) < mean < float(upper) < 89.38
    g = np.array([.6, -.3, -sqrt(.39)])
    v = g*np.array([1., 1., -1.])
    t = .4
    for tau in np.linspace(0, 1, 501):
        _, _, _, rho, current = components(tau, n, 0., 1.)
        sigma = (rho-4*cos(tau))*t
        j = current[0]*g+4*sin(tau)*v
        (a, fa), (b, fb) = contact.counterstreams(sigma, j, stock(t))
        assert np.linalg.norm(fa) < a and np.linalg.norm(fb) < b
        assert a-b == pytest.approx(sigma, abs=1.e-13)
        np.testing.assert_allclose(fa-fb, j)
        # div g = -3t, div v = -t. Check both continuity equations.
        derivative = 4*t*(-omega_fast*sin(omega_fast*tau)+sin(tau))
        divergence = (-3*current[0]-4*sin(tau))*t
        for sign in (1, -1):
            assert abs(sign*(derivative+divergence)/2) < 2.e-12
    with pytest.raises(ValueError, match="insufficient"):
        contact.counterstreams(1., [1., 0., 0.], 2.)
