"""Check exposure bounds against the archives and an independent decimal construction."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import json
from pathlib import Path

import pytest

from bhsm.systems.encapsulation_exposure import _sharp, audit

ROOT = Path(__file__).resolve().parents[1]
OP = json.loads((ROOT/"artifacts/systems/operation_muon_family_pauli_20261215.json").read_bytes())
HIST = json.loads((ROOT/"docs/BHSM_COMPLETION_GAP_CLOSURE_V2.json").read_bytes())["lepton_eta"]
ETA = HIST["preferred_candidate"]["eta_l"]
FAMILY, REFERENCE = OP["family"], OP["post_comparison"]


def contains(interval, value):
    lo, hi = map(D, interval)
    assert lo <= value <= hi
    assert hi-lo <= D("1e-18")


@pytest.fixture(scope="module")
def record():
    return audit(FAMILY, REFERENCE, ETA)


def targets():
    return [D(REFERENCE[k])/D(FAMILY[k]) for k in ("e_tau", "mu_tau")]


def test_sharp_extremizer_and_log_bracket(record):
    bounds = record["free_mean"]
    with localcontext() as context:
        context.prec = 60
        e, mu = targets()
        # Bisect the ratio in the exposure variable, independent of polynomial inversion.
        a, b = D(0), D(1)
        for _ in range(155):
            r = (a+b)/2
            if (1-(-18*r).exp())*(1-mu) > (1-(-5*r).exp())*(1-e):
                a = r
            else:
                b = r
        p = (1-mu)/(1-(-5*r).exp())
        assert 0 < p < 1
        assert abs(1-p+p*(-18*r).exp()-e) < D("1e-43")
        contains(bounds["minimum_peak"], r)
        contains(bounds["exp_minus_peak"], (-r).exp())
        contains(bounds["extremal_weight_at_peak"], p)
        contains(bounds["minimum_mean"], p*r)
        contains(bounds["minimum_mean_over_historical"], p*r/D(str(ETA)))
        assert p*r > D(str(ETA))


def test_exact_two_atom_control_and_infeasible_target():
    x, p = Q(97, 100), Q(1, 4)
    root, _, weight = _sharp(1-p+p*x**18, 1-p+p*x**5)
    assert root.lo <= x <= root.hi and weight.lo <= p <= weight.hi
    with pytest.raises(ValueError, match="feasible"):
        _sharp(Q(1, 4), Q(9, 10))


def test_fixed_mean_and_anisotropic_rejections(record):
    with localcontext() as context:
        context.prec = 60
        e, mu = targets()
        eta = D(str(ETA))
        c = D(18)**2/25
        a, b = (-18*eta).exp(), (-5*eta).exp()
        fixed = record["historical_mean"]
        contains(fixed["gap_ratio"], (e-a)/(mu-b))
        contains(fixed["gap_ratio_ceiling"], c)
        gap = e-a-c*(mu-b)
        assert gap > 0 and mu > b
        contains(fixed["max_relative_error_floor"], gap/(e+c*mu))
        contains(fixed["e_relative_error_floor_if_mu_exact"], gap/e)
        ani = record["rho_at_least_two"]
        assert mu**3 > e
        contains(ani["max_relative_error_floor"], (mu**3-e)/(e+3*mu**3))
        contains(ani["e_relative_error_floor_if_mu_exact"], (mu**3-e)/e)


def test_archive_separation_and_replay(record):
    assert not record["physical_prediction"] and not record["exposure_law_derived"]
    assert json.dumps(record, sort_keys=True) == json.dumps(audit(FAMILY, REFERENCE, ETA), sort_keys=True)
    with pytest.raises(ValueError, match="hold out"):
        audit(FAMILY, dict(REFERENCE, inputs_to_projection=True), ETA)
    with pytest.raises(ValueError, match="family order"):
        audit(dict(FAMILY, slots=FAMILY["slots"][::-1]), REFERENCE, ETA)
