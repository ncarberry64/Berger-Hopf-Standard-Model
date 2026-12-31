"""Check periodic candidate phases, reciprocal forces, omitted modes and angular mismatch."""
import numpy as np
import pytest

from bhsm.systems import cycle_source, motion_resonance as m
from bhsm.systems.directional_vertices import Strain, frames
from scripts import bhsm_level_exchange as driver


@pytest.fixture(scope="module")
def electron():
    return driver.saved.load(driver.ROOT, driver.saved.ELECTRON)


@pytest.fixture(scope="module")
def main(electron):
    levels = m.Levels(m.environment(electron, 5, 7, 10))
    fit = m.Fit(levels)
    return fit, fit.solve()


def test_phase_test_uses_both_angular_planes(main):
    fit, _ = main
    selected = m.phase(fit.l, 16, .84910405)
    assert .8036 < selected["positive"] < .8037
    a, b = m.linear_shift(fit.l, 16, selected["positive"])
    assert abs(sum(a-b)) < 1.e-10
    assert abs(sum(a-b)-(a[3]-b[3])) > .002
    assert m.phase(fit.l, 18, .84910405)["positive"] is None
    assert m.phase(fit.l, 14, .84910405)["requires_extra_angular_rows"]


def test_orbit_norm_charge_and_return_energy(main):
    fit, solution = main
    data = m.verify(fit, solution)
    assert data["norm_residual"] < 1.e-11
    assert .79562 < data["positive"] < .79563
    assert data["contrast_floor"] > .802
    assert data["geometric"][0] < -.00012
    assert data["angular_line"] > .8
    assert data["current_residual"] < 1.e-11
    assert data["response_error"] < 1.e-11
    assert 6.4882 < data["live"] < 6.4883
    assert .00019 < data["moving_part"] < .00020


def test_omitting_resonant_maxwell_field_breaks_equations(main):
    fit, (t, c, p, v) = main
    reduced = p.copy()
    reduced[fit.rp] = 0.
    assert abs(p[1, 7]) > 1.e-7
    assert m.verify(fit, (t, c, reduced, v))["current_residual"] > 1.e-5


def test_original_vertices_on_rotated_wave(main):
    fit, (t, c, p, v) = main
    layer = fit.l.layer
    op = [Strain(layer.r, f) for f in frames(layer.r.a, 2)[2]]
    nu = 6.5+.001*t[0]
    _, _, _, shift, strain = fit.response(fit.states(c, p, v))
    for j in (0, 3, 11, 22):
        time = 2*np.pi*j/(fit.n*fit.N)
        omega = nu+fit.n*fit.k
        phases = np.exp(-1j*omega*time)
        z = fit.l.p@(phases@c)
        dz = fit.l.p@((-1j*omega*phases)@c)
        w = fit.n*np.arange(fit.K+1)
        cosine, sine = 2*np.cos(w*time), -2*np.sin(w*time)
        state = np.r_[z.real, z.imag, cosine@p-p[0], sine@v]
        flow = layer.rate(state, layer.sources(state), shift[j])
        for vertex, scale in zip(op, strain[j]):
            flow += scale*vertex.jet(state)[1]
        assert max(abs(flow-np.r_[dz.real, dz.imag, (w*sine)@p, -(w*cosine)@v])) < 1.e-11


def test_finer_angle_exposes_unsolved_rows(electron):
    levels = m.Levels(m.environment(electron, 5, 9, 10))
    fit = m.Fit(levels)
    solution = fit.solve()
    data = m.verify(fit, solution)
    assert data["projected_only"] and "live" not in data
    assert len(data["missing_angular_rows"]) == 2
    q, _ = np.linalg.qr(cycle_source.harmonic(levels.layer.skin, 16).source)
    x = fit.states(*solution[1:])
    j = np.array([levels.layer.sources(state)[2] for state in x])
    drive = np.fft.rfft(j, axis=0)[1]/fit.N
    assert np.linalg.norm(drive-q@(q.T@drive)) > .0004


@pytest.mark.parametrize("n,low,high", [(20, .125, .126), (22, .079, .080)])
def test_high_gap_alternatives(electron, n, low, high):
    levels = m.Levels(m.environment(electron, 5, 9, 10))
    data = m.candidate(levels, n)
    assert not data["missing_angular_rows"]
    assert low < data["positive"] < high
    assert data["contrast_floor"] > .11 and data["live"] < -21
    assert m.phase(levels, 24, .85)["positive"] is None
