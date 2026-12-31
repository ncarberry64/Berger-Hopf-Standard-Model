"""Moving boundary checks in the smooth deformation, using only saved fields."""
import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import deformation, moving_flux as mf
from scripts.bhsm_electron_integration import inputs


@pytest.fixture(scope="module")
def snapshot():
    raw = inputs()
    fine = raw["deformation"]["results"]["scan"][-1]
    run, sol, _ = deformation.resume(raw, fine)
    return run, sol, fine["marker"]


def test_local_flux_and_integrated_continuity(snapshot):
    run, sol, marker = snapshot
    for method in (mf.measure, mf.energy_cut):
        result = method(run, sol)
        check = method(run, sol, limit=68)
        for name, value in result.items():
            np.testing.assert_allclose(value, check[name], atol=1.e-10, rtol=0.)
        assert result["balance_error"] < 1.e-10
        assert result["integrand_imag"] < 1.e-12
        assert result["net"] < 0 < result["tilt"]
        np.testing.assert_allclose(result["net"], 2*run.z.imag*result["charge_change"], atol=1.e-10)
        # Sample the two physical harmonics with independent initial phases.
        a, b = np.asarray(result["harmonics"])@[1., 1j]
        angles = 2*np.pi*np.arange(11)/11
        wave = 2*(a*np.exp(1j*(angles[:, None]+.32))+b*np.exp(1j*(angles-.5))).real
        assert abs(np.mean(wave)) < 1.e-12
        assert abs(np.sqrt(np.mean(wave**2))-result["signed_rms"]) < 1.e-12
        assert .159 < result["signed_rms"] < .160
    normal = mf.measure(run, sol)
    for key in ("bulk", "moving_cut", "rest_charge", "charge_change"):
        reference = dict(rest_charge="reference_charge", charge_change="positive_charge").get(key, key)
        assert abs(normal[key]-marker[reference][0]) < 1.e-10
    assert abs(normal["swept"]) < 1.e-13


def test_energy_frame_changes_the_selected_cut(snapshot):
    run, sol, marker = snapshot
    normal, energy = mf.measure(run, sol), mf.energy_cut(run, sol)
    # The signed zero of the slice normal maximizes the signed charge on the slice.
    expected = 2*marker["gradient"][0]*energy["shift_from_normal"]**2
    assert 0 < expected < 1.e-6
    assert abs((normal["charge_change"]-energy["charge_change"])-expected) < 1.e-12
    assert abs(energy["swept"]) > 1.e-4
    assert abs(energy["net"]-normal["net"]) < 2.e-10


def test_flux_linearization_against_inverted_triad():
    from types import SimpleNamespace as NS
    w = NS(h=np.array([.05]), b=np.array([[.14, .17, -.11]]),
           q=np.array([[[.1, .2, .3], [.2, -.12, .22], [.3, .22, .02]]]))
    j = np.array([[[1.2, -.2, .3], [.1, .3, -.4]]])
    rho = np.array([[1., .5]])
    def direct(a):
        return (1+a*w.h[0])*(j@np.linalg.inv(expm(a*w.q[0]/2)))-a*rho[..., None]*w.b
    h = 1.e-5
    np.testing.assert_allclose((direct(h)-direct(-h))/(2*h), mf._drift(w, rho, j), atol=1.e-10, rtol=0.)
