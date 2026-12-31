"""Check shape-history extremal bounds directly in the length variables."""
from copy import deepcopy
from decimal import Decimal as D, localcontext
import json
from pathlib import Path

import pytest

from bhsm.systems.shape_history import audit


ROOT = Path(__file__).resolve().parents[1]
MUON = json.loads((ROOT/"artifacts/systems/operation_muon_family_pauli_20261215.json").read_bytes())
SHAPE = D(MUON["family"]["shape"])
PI = D("3.1415926535897932384626433832795028841971693993751058209749445923")


@pytest.fixture(scope="module")
def record():
    return audit(MUON, float(SHAPE))


def targets():
    return tuple(D(MUON["post_comparison"][key])/D(MUON["family"][key])
                 for key in ("mu_tau", "e_tau"))


def contains(interval, value):
    lo, hi = map(D, interval)
    assert lo <= value <= hi and hi-lo <= D("2e-18")


def factors(h):
    """Compute both scalar costs independently from their two inverse lengths."""
    a = SHAPE*h.exp()
    return tuple((-(D(k*(k+2))+(a*a-1)*(k-2*j)**2)/(4*PI)).exp()
                 for k, j in MUON["family"]["slots"][1:])


@pytest.mark.parametrize("case", ["two_sided", "nonnegative_log_shape"])
def test_direct_endpoint_mixture(record, case):
    with localcontext() as context:
        context.prec = 56
        mu, electron = targets()
        baseline = factors(D(0))
        def mixture(peak):
            a, b = factors(peak)
            c, d = factors(-peak if case == "two_sided" else D(0))
            p = (c-mu*baseline[0])/(c-a)
            return p, (p*b+(1-p)*d)/baseline[1], a/baseline[0], c/baseline[0]

        bound = record["fixed_width"][case]
        left, right = map(D, bound["minimum_peak_abs_log_shape"])
        assert mixture(left)[1] < electron < mixture(right)[1]
        for _ in range(70):
            midpoint = (left+right)/2
            if mixture(midpoint)[1] < electron:
                left = midpoint
            else:
                right = midpoint
        p, achieved, low, high = mixture(right)
        assert 0 < p < 1 and abs(achieved-electron) < D("1e-36")
        contains(bound["weight_at_low_mu_factor"], p)
        contains(bound["low_mu_factor"], low)
        contains(bound["high_mu_factor"], high)


def test_log_and_mean_diagnostics(record):
    with localcontext() as context:
        context.prec = 56
        mu, e = targets()
        contains(record["target"]["mu"], mu)
        contains(record["target"]["electron"], e)
        fixed = record["fixed_width"]
        threshold = SHAPE**2-4*PI*mu.ln()
        assert threshold > SHAPE**2
        contains(fixed["mean_shape_squared_lower"], threshold)
        # A static effective shape meeting the muon ratio must miss the electron ratio.
        h = (threshold.sqrt()/SHAPE).ln()
        realized = factors(h)[1]/factors(D(0))[1]
        contains(fixed["log_average"]["electron_if_mu_exact"], realized)
        contains(fixed["log_average"]["electron_relative_shortfall"], (e-realized)/e)


def test_fixed_volume_lengths_reconstruct_log_averages(record):
    with localcontext() as context:
        context.prec = 56
        volume = record["fixed_volume"]
        assert not volume["static_compatible"] and not volume["one_sided_log_average_compatible"]
        # Recover transverse and axial lengths directly from a weighted two-endpoint history.
        peak = D(volume["minimum_peak_abs_log_shape"][0])
        p = D(volume["weight_at_negative_log_shape"][0])
        def scales(h):
            a, c = (h/3).exp(), (-2*h/3).exp()
            assert abs(a*a*c-1) < D("1e-54")
            return 1/(a*a), 1/(c*c)
        z, w = [p*u+(1-p)*v for u, v in zip(scales(-peak), scales(peak), strict=True)]
        assert min(z, w) > 1
        for key, value in (("transverse_inverse_squared", z), ("axial_inverse_squared", w),
                           ("static_inverse_squared_volume", z*z*w),
                           ("static_required_volume", 1/(z*w.sqrt()))):
            assert abs(D(volume[key][0])-value) < D("4e-18")
        for target, (k, j) in zip(targets(), MUON["family"]["slots"][1:], strict=True):
            q2 = (k-2*j)**2
            loss = ((k*(k+2)-q2)*(z-1)+SHAPE**2*q2*(w-1))/(4*PI)
            assert abs(loss+target.ln()) < D("2e-18")


def test_provenance_and_guardrails(record):
    assert not any(record[key] for key in ("history_selected", "physical_prediction", "inputs_to_projection"))
    assert json.loads(json.dumps(record)) == record
    bad = deepcopy(MUON)
    bad["post_comparison"]["inputs_to_projection"] = True
    with pytest.raises(ValueError, match="hold out"):
        audit(bad, SHAPE)
    with pytest.raises(ValueError, match="shape convention"):
        audit(MUON, 1)
    bad = deepcopy(MUON)
    bad["family"]["slots"].reverse()
    with pytest.raises(ValueError, match="family order"):
        audit(bad, SHAPE)
