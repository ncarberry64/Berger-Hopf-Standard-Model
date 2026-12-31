"""Check the two operators and the two normalization conventions separately."""
from math import cos, pi, sin

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import mixed_conventions as m
from scripts import bhsm_mixed_flow as study


def test_spatial_operator_in_four_independent_directions():
    # Cartesian great circles on S^3. Trace second derivatives over three tangents.
    rng = np.random.default_rng(829)
    for _ in range(12):
        frame = np.linalg.qr(rng.normal(size=(4, 4)))[0]
        x = frame[:, 0]
        chi = np.arccos(x[0])
        for mode in np.eye(4):
            v, sky, full = m.laplacian(chi, mode[0], mode[1:]@x[1:]/sin(chi), 1.7)
            assert abs(v-mode@x) < 2e-15
            assert abs(sky+2*mode[1:]@x[1:]) < 2e-15
            # Exact centered difference for first harmonics.
            h = .47
            trace = 0.
            for t in frame[:, 1:].T:
                plus, minus = x*cos(h)+t*sin(h), x*cos(h)-t*sin(h)
                trace += mode@(plus-2*x+minus)/(2*(1-cos(h)))
            assert abs(trace/1.7**2-full) < 1.e-14


def test_canonical_vertex_invariant_under_coordinate_change():
    for coefficient in (.011, 3., 16., 109.):
        for multiplier in (.25, 3., 12.):
            a = m.canonical_squared(.71, coefficient)
            b = m.canonical_squared(.71*multiplier, coefficient*multiplier**2)
            assert a == pytest.approx(b)
    with pytest.raises(ValueError):
        m.canonical_squared(2., 0.)


def test_same_start_opposite_directions_and_logistic_sign():
    key = "artifacts/action_extension/BHSM_AE3_C2_PHOTON_SYMBOL_AUDIT.json"
    data = m.audit(study.load(study.ROOT, key))["fine_structure"]
    start = 12*pi*pi
    pair = data["fixed_vertex_control_after_separate_initial_matching"]
    assert abs(pair["kinetic_Xi_inverse_alpha"]*137.036-start**2) < 1.e-7
    assert pair["kinetic_Xi_inverse_alpha"] < start < pair["kinetic_reciprocal_Xi_inverse_alpha"]
    assert abs(start*(1+12.1*data["calibrated_beta"])-137.036) < 1.e-7
    revised = data["revised_logistic_if_same_identification"]
    for beta, end in ((.013, revised["inverse_low"]), (revised["beta_needed_if_fitted"], 137.036)):
        sol = solve_ivp(lambda t, x: -beta*x*(1-x), (0., -12.1), [1/start],
                        rtol=1.e-12, atol=1.e-15)
        assert sol.success and abs(1/sol.y[0, -1]-end) < 1.e-7
    assert not data["physical_kinetic_coefficient_selected"]
