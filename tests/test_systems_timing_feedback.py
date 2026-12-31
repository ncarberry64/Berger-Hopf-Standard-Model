"""Independent checks of the nonlinear return to the two angular components."""
import json

import numpy as np
import pytest
from scipy.linalg import expm_frechet

from bhsm.systems import timing_charge, timing_feedback as feedback
from bhsm.systems import timing_kinetic as kin, timing_series as series
from scripts.bhsm_timing import inputs, ROOT


@pytest.fixture(scope="module")
def launch():
    r, _, z, v, marker = feedback.resume(inputs())
    return r, z, v/v[np.argmax(abs(v[:r.d.n]))], marker


def test_action_derivatives_and_retarded_inverse(launch):
    g = kin.Orbits(launch[0], 12, 16)
    e = np.exp(1j*g.times[:, None, None])
    # z1 carries (1,0). Its two Fourier coefficients vanish at opposite endpoints.
    w = g.a*e+g.b/e
    _, dt, dp, dq = g.jet(w, kin.A)
    np.testing.assert_allclose(dt, g.a*e-g.b/e, atol=1.e-12)
    for nodes, derivative in ((g.p, dp), (g.q, dq)):
        exact = .5*(g.a*e/(1+nodes)-g.b/e/(1-nodes))
        np.testing.assert_allclose(derivative, exact, atol=2.e-12)
    z = launch[1]
    np.testing.assert_allclose(g.invert(z*w-dt, kin.A, z), w, atol=1.e-11)


def test_two_axis_hamiltonian_and_projected_return(launch):
    r, z, v, _ = launch
    grid = kin.Orbits(r, 24, 40)
    f = kin.first_order(grid, v)
    waves = series.waves(grid, *series.operators(grid), v)
    for key in (kin.A, kin.B):
        h = f[1][key]-f[3][key]-.5*kin.dot(f[0], kin.mv(f[2][key], f[0]))
        np.testing.assert_allclose(waves[key], h, atol=5.e-13)
    projected = kin.transport(grid, f, z)
    out = kin.project(grid, [projected])[0]
    d = r.d
    np.testing.assert_allclose(out[d.s:, 0], d.h[d.s:, d.c:d.s]@v[d.c:d.s], atol=1.e-7)
    assert abs(projected.mean[1]+projected.mean[2]) < 1.e-8
    assert np.linalg.norm(out[:, 2]) > np.linalg.norm(out[:, 4]) > 100.


def test_returned_stress_against_exact_metric(launch):
    r, z, v, _ = launch
    grid = kin.Orbits(r, 14, 24)
    fields = kin.first_order(grid, v)
    s = kin.transport(grid, fields, z, both=False)
    k = kin.A
    j = np.unravel_index(np.argmax(abs(fields[2][k]).sum(axis=(-2, -1))), s.first.shape)
    normal = fields[0][j]
    h, q = fields[1][k][j], fields[2][k][j]
    b0 = grid.i0[j[1:]]
    b1, b2, b3 = s.first[j], s.second[kin.O][j], s.brightness[j]
    probe = np.array([[.3, -.27, .14], [-.27, .1, -.1], [.14, -.1, -.4]])
    target = kin.contract(probe, s.stress[j])+.5*b3*(normal@probe@normal)
    # Extract order three, angular number one by two Fourier sums. Remove the
    # large pure population term analytically before numerical differencing.
    total = 0j
    for phase in np.exp(2j*np.pi*np.arange(8)/8):
        for a in .1*np.exp(2j*np.pi*np.arange(8)/8):
            shape = 2*a*(q*phase).real
            clock = 1+2*a*(h*phase).real
            mat, grad = expm_frechet(-shape, -probe)
            root = np.sqrt(normal@mat@normal)
            density = b0+2*a*(b1*phase).real+a*a*(b2+2*(s.second[2, 0][j]*phase**2).real)
            force = .5*density*(clock*(normal@grad@normal)/root+normal@probe@normal)
            total += force/(phase*a**3*64)
    np.testing.assert_allclose(target, total, atol=1.e-8, rtol=2.e-9)


def test_physical_power_reversion():
    # x = epsilon (1 + c epsilon^2). In s = |x|^2, the rate is 1+2cs-6c^2s^2.
    c = -3.4
    raw, actual = series.rate_series(np.array([[1.+0j], [c], [0.]]))
    np.testing.assert_allclose(raw[:, 0], [1, 2*c, -2*c*c])
    np.testing.assert_allclose(actual[:, 0], [1, 2*c, -6*c*c])


def test_repeat_transport_conserves_both_axes(launch):
    r, z, v, marker = launch
    grid = kin.Orbits(r, 24, 36)
    out, budgets, err = series.series(r, v, z, grid, marker, last=5)
    assert len(budgets) == 3 and max(err) < 1.e-7
    for entry in budgets:
        assert entry["relative_error"] < 1.e-7
        assert entry["path"][1]*entry["path"][2] < 0
    assert out[1, 0].real < 0 and out[2, 0].real > 0
    assert out[1, 0].imag*out[1, 2].imag < 0


def test_restored_cubic_forcing_and_limits(launch):
    r, z, v, marker = launch
    d = r.d
    document = json.loads((ROOT/"artifacts/systems/timing.json").read_bytes())
    assert document["turns"] == 1432 and document["additional_trips"] == 0
    assert not any(document[k] for k in ("stability_proved", "encapsulation_proved",
                                         "physical_prediction", "FULL_BHSM_COMPLETE"))
    data = document["results"]
    fine = data["cubic"][-1]
    assert not data["saturation_established"] and not fine["dipole_closed"]
    assert max(data["changes"].values()) < 1.e-7
    f = np.zeros((len(v), 1), complex)
    f[np.r_[:d.c, d.s:len(v)], 0] = np.array(fine["forcing"])@[1., 1j]
    # The optical return has no direct charged or Maxwell source. Recompute
    # these rows before the solve so a sign error cannot hide in the dipole.
    matter = timing_charge.depletion(r, v)+timing_charge.second(r, v, z)
    np.testing.assert_allclose(f[:d.c, 0], matter[:d.c], atol=1.e-11, rtol=0.)
    z3 = z+2j*z.imag
    w, adjoint = feedback.continuation(r, v, z, fine)
    delta = np.zeros_like(v)
    delta[d.q] = (1.+.2j)*np.arange(d.q.stop-d.q.start)
    response = series.forced(d, z3, delta[:, None])[:, 0]
    assert abs(feedback.dipole(r, response, z3)-adjoint@delta) < 1.e-10
    assert np.linalg.norm(z3*(d.g@w)-d.h@w-f[:, 0]) < 1.e-8
    np.testing.assert_allclose(d.scale[d.q]*w[d.q], np.array(fine["returned_profile"]["tensor"])@[1, 1j],
                               atol=1.e-10, rtol=0.)
    assert abs(feedback.dipole(r, v, z)) < 1.e-10
    assert abs(feedback.dipole(r, w, z3)) > .0006
    assert fine["omitted_dipole_size"] > .0006
    assert fine["total"][0][0] < 0 < fine["total"][2][0]
    assert min(data["repeated"][-1]["samples"][1]["growth_ratio"][-1]) > .5
