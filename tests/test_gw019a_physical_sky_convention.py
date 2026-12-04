"""Guard the physical AIPS convention, independently of fit/injection agreement.

The reference is official AIPS SHISIN + VISDFT/QXXPTS and the independently
traced Obit SkyGeom/SkyModel implementation. See the dated packet's source audit.
Synthetic forward-and-inverse consistency alone did not catch the old reflection.
"""
from pathlib import Path
import importlib.util
import numpy as np


def response_module():
    root = Path(__file__).resolve().parents[1]
    path = root / ('artifacts/lensing/gw019a_20261204/snapshot/'
                   'gw019a_finechannel_20261204/injection/response.py')
    spec = importlib.util.spec_from_file_location('gw019a_reviewed_response', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def data(u=0.0, v=0.0, w=0.0, width=0.0):
    return {'u': np.array([u]), 'v': np.array([v]), 'w': np.array([w]),
            'frequency_hz': np.array([1.65e9]),
            'channel_width_hz': np.array([width]), 'integration_s': np.array([0.0])}


def test_east_and_north_quarter_turn_have_positive_imaginary_visibility():
    response = response_module()
    quarter_turn_baseline = 1.0 / (4.0 * response.ARCSEC)
    # A positive east point on positive u, and positive north on positive v,
    # both have +i AIPS visibility at a quarter-turn geometric path difference.
    east = response.compact_response(data(u=quarter_turn_baseline), [1.0, 0.0])
    north = response.compact_response(data(v=quarter_turn_baseline), [0.0, 1.0])
    np.testing.assert_allclose(east, [1j], atol=1e-14, rtol=0)
    np.testing.assert_allclose(north, [1j], atol=1e-14, rtol=0)


def test_general_spherical_w_phase_is_negative_off_axis_for_positive_w():
    response = response_module()
    value = response.compact_response(data(w=1e7), [2.0, 0.0])[0]
    # SHISIN returns +2pi*(n-1); n<1 off axis. This tests the general spherical
    # helper, not the inconsistent isolated legacy SMODEL point branch.
    assert -0.01 < value.imag < -0.001


def test_native_channel_smearing_adds_physical_sky_and_instrument_delay():
    response = response_module()
    sample = data(width=5e5)
    # Sky delay is +0.4 channel cycles and CL residual delay is +0.3.
    # The physical native integral therefore attenuates by sinc(0.7), not sinc(0.1).
    sample['u'][:] = (0.4 / 5e5) * 1.65e9 / response.ARCSEC
    sample['instrument_delay_seconds'] = np.full((1, 2), 0.3 / 5e5)
    sample['instrument_rate_hz'] = np.zeros((1, 2))
    sample['applied_rate_decorrelation_factor'] = np.ones((1, 2))
    actual = abs(response.compact_response(sample, [1.0, 0.0])[0])
    np.testing.assert_allclose(actual, np.sinc(0.7), atol=1e-12, rtol=0)
