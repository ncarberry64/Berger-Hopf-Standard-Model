"""Independent four-leg feedback checks with both Gauss and wave response."""
from pathlib import Path
import json

import mpmath as mp
import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import parent_slip as slip


@pytest.mark.parametrize("control", [slip.BAND, slip.RMS])
def test_envelope_bounds_nonzero_initial_wave_source(control):
    with mp.workdps(90):
        exact = slip.envelope(4, *control)
        p, w, n, top = (mp.mpf(t.numerator)/t.denominator for t in (*control, exact))
        b, c = p*n/900, p*n/600
        r = mp.sqrt(b*b/4+c)
        solution = w/n*(mp.exp(2*b)*(mp.cosh(4*r)+b*mp.sinh(4*r)/(2*r))-1)
        assert 0 < top-solution < mp.mpf("1e-20")

    p, w, n = map(float, control)
    def evolve(_, state):
        err, memory = state
        forcing = w+n*err
        return p*(forcing/900+memory/600), forcing

    trajectory = solve_ivp(evolve, [0, 5], [0., 0.], t_eval=[4., 5.], rtol=1.e-12, atol=1.e-14)
    assert trajectory.success and trajectory.y[0, 0] == pytest.approx(float(exact), abs=1.e-11)
    target = .14 if control == slip.BAND else .029
    assert trajectory.y[0, 0] < target < trajectory.y[0, 1]
    # Omitting the additive free transverse source would give a much smaller error.
    def omit(_, state):
        y, z = state
        return p*((w+n*y)/900+z/600), n*y
    reduced = solve_ivp(omit, [0, 4], [0., 0.], rtol=1.e-11, atol=1.e-14)
    assert reduced.y[0, -1] < trajectory.y[0, 0]/2


def test_four_leg_source_estimate_uses_signed_density_and_all_components():
    rng = np.random.default_rng(5231)
    matrices = np.array([np.kron([[0, 1], [1, 0]], s) for s in
                         ([[0, 1], [1, 0]], [[0, -1j], [1j, 0]], np.diag([1, -1]))])
    free = rng.normal(size=(4, 80, 4))+1j*rng.normal(size=(4, 80, 4))
    free *= np.sqrt(2)/np.linalg.norm(free, axis=2, keepdims=True)
    displacement = (rng.normal(size=free.shape)+1j*rng.normal(size=free.shape))*1.e-6
    leg = np.linalg.norm(displacement, axis=2)
    limit = 12*max(np.sqrt(np.mean(leg**2, axis=1)))
    assert leg.max() < .14e-4

    def signed(x):
        return np.einsum("h,hqi,kij,hqj->qk", [1, 1, -1, -1], x.conj(),
                         np.concatenate(([np.eye(4)], matrices)), x).real
    diff = signed(free+displacement)-signed(free)
    assert np.sqrt(np.mean(diff[:, 0]**2)) < limit
    assert np.sqrt(np.mean(np.sum(diff[:, 1:]**2, axis=1))) < limit


def test_pressure_and_singular_margin_against_saved_scale():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/finite_surface.json"
    data = json.loads(path.read_bytes())
    report = slip.audit(data)
    mu = float(data["results"]["screened"]["mu0"])
    delta = 1.e-4
    assert mu/20-np.sqrt(2)*float(report["band_error_per_offset_below"])*delta > 2.e-6
    t = np.linspace(0, 4, 1001)
    mass = mu*(1+np.sin(np.pi*t)**2/64)
    trace = delta**2/(24*32*np.pi**2)+8*.029*delta*(np.sum(abs(np.diff(mass)))+max(mass))
    assert trace/mu < 1/37000
    assert not report["physical_prediction"] and not report["infinite_time_stability_proved"]
    data["results"]["transport"]["analytic_weight"] = "1"
    with pytest.raises(ValueError, match="scale"):
        slip.audit(data)
