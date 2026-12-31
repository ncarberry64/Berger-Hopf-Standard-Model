"""Independent checks on the two-vertex numerator and kinetic inequalities."""
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import channel_joint


@pytest.fixture(scope="module")
def inputs():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    muon = json.loads((root/"operation_muon_family_pauli_20261215.json").read_bytes())
    states = json.loads((root/"encapsulation_response.json").read_bytes())
    return muon["family"], muon["post_comparison"], states["results"]["channels"]


def test_sources_and_held_out_ratios(inputs):
    family, ref, channels = inputs
    result = channel_joint.audit(*inputs)
    changed = channel_joint.audit(family, dict(ref, mu_tau=".0594"), channels)
    assert changed["before_comparison"] == result["before_comparison"]
    assert changed["sharp"] != result["sharp"]
    assert not result["physical_prediction"] and not result["physical_poles_derived"]
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    with pytest.raises(ValueError, match="held-out"):
        channel_joint.audit(family, dict(ref, inputs_to_projection=True), channels)
    with pytest.raises(ValueError, match="low centers"):
        channel_joint.audit(family, ref, dict(channels, returned_center=.56))
    with pytest.raises(ValueError, match="affine gap"):
        channel_joint.audit(family, dict(ref, mu_tau=family["mu_tau"]), channels)


def test_threshold_is_sharp_with_complex_affine_masses(inputs):
    family, ref, _ = inputs
    sharp = channel_joint.audit(*inputs)["sharp"]
    a, b = (Q(family[k]) for k in ("e_tau", "mu_tau"))
    e, m = (Q(ref[k]) for k in ("e_tau", "mu_tau"))
    w = (b-a)/(1-a)
    lo, hi = map(Q, sharp["average_center_floor"])

    def endpoint_margin(center):
        # Both legs have the same static rank-one Gram form. Use opposite
        # endpoint signs for the complex numerator to saturate the triangle.
        def norm(t):
            return ((center-t)/(1-center))**2
        z_e = -e*norm(a)
        z_mu = z_e+(1-z_e)*(b-a)/(1-a)
        return m*norm(b)-z_mu

    assert lo > Q(".5300134") and hi-lo <= Q(1, 10**18)
    assert endpoint_margin(lo) <= 0 <= endpoint_margin(hi)
    q, r = map(Q, sharp["equal_light_weights_tau_floor"])
    assert (a+b+q)/(2+q) <= hi and (a+b+r)/(2+r) >= lo
    assert q > Q("2.12698")


def test_two_unequal_complex_kinetic_legs_and_signed_mass():
    rng = np.random.default_rng(2601)
    a, b = .0003, .06
    t = np.array([a, b, 1.])
    v = np.stack([np.ones(3), t], axis=1)
    weight = (b-a)/(1-a)
    for _ in range(48):
        poles = 1+10**rng.uniform(-2, 2, 5)
        z = np.r_[sorted(rng.uniform(0., 1., 2)), 1.]
        ends, observed = [], []
        for _ in range(2):
            factors = rng.normal(size=(5, 2))+1j*rng.normal(size=(5, 2))
            amplitudes = abs(factors@v.T)**2
            kinetic = (amplitudes/(poles[:, None]-z)).sum(axis=0)
            observed.append(kinetic/kinetic[-1])
            ends.append((amplitudes/(poles[:, None]-1)).sum(axis=0)/kinetic[-1])
        d_e, d_m, _ = np.sqrt(np.prod(observed, axis=0))
        f_e, f_m, _ = np.mean(ends, axis=0)
        assert d_e <= f_e+1.e-13 and d_m <= f_m+1.e-13
        odd = v@(rng.normal(size=2)+1j*rng.normal(size=2))
        e, m = abs(odd[:2]/odd[2])/[d_e, d_m]
        assert weight <= m*f_m+(1-weight)*e*f_e+1.e-13


def test_quadratic_budget_is_a_divided_difference(inputs):
    family, ref, _ = inputs
    a, b = (Q(family[k]) for k in ("e_tau", "mu_tau"))
    e, m = (Q(ref[k]) for k in ("e_tau", "mu_tau"))
    # Opposite electron phase, canonical kinetic factors and unit tau.
    coeff = ((1-m)/(1-b)-(m+e)/(b-a))/(1-a)
    low = channel_joint.audit(*inputs)["low_centers"]
    left, right = map(Q, low["quadratic_only_floor"])
    assert left <= coeff <= right
    assert Q(low["max_relative_error_floor"][0]) > Q(".00102174")
    assert Q(low["mu_relative_error_floor_if_e_exact"][0]) > Q(".00102639")


def test_optional_spectral_budget_with_common_positive_block(inputs):
    # Non-collinear complex channel couplings produce an odd signed density.
    rng = np.random.default_rng(404)
    for _ in range(50):
        poles = 1+10**rng.uniform(-2, 3, 6)
        v = np.array([1., rng.uniform()])
        z = rng.uniform(.01, 1.)
        l, r = (rng.normal(size=(2, 6, 2))+1j*rng.normal(size=(2, 6, 2)))@v
        kl, kr = [(abs(x)**2/(poles-z)).sum() for x in (l, r)]
        mixed = np.sqrt(poles)*l.conj()*r
        delta = (mixed/(poles-z)).sum()-(mixed/poles).sum()
        assert abs(delta) <= z*np.sqrt(kl*kr/min(poles))+1.e-12
    row = channel_joint.audit(*inputs)["optional_spectral"]
    assert Q(row["spectral_fraction_per_gap_mass_floor_if_static_affine"][0]) > Q(".00096371")
    assert Q(row["gap_mass_ceiling_if_static_affine"][1]) < 1038
