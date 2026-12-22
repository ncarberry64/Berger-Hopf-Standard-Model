"""Tests of exterior identifiability with independent projection and null controls."""
import json
from fractions import Fraction as F
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import metric_response as metric
from bhsm.systems.phase_bounds import Ball


R = (F(3, 2), F(8, 5), F(5), F(11, 2))


def test_archived_geometry_control():
    path = Path(__file__).resolve().parents[1] / "artifacts/systems/baseline.json"
    base = json.loads(path.read_bytes())["results"]
    result = metric.audit(base)
    assert json.loads(json.dumps(result, allow_nan=False)) == metric.audit(base)
    assert result["physical_prediction"] is False
    assert result["empirical_reference"] is None
    assert F(result["relative_error_upper"]) <= F(1, 2**50)
    assert result["other_scale_excluded"]
    lo, hi = map(F, result["recovered_scale_cube"])
    assert lo <= 1 <= hi
    controls = result["bounded_control"]
    assert F(controls["changed_series_fourth_required"][0]) > F(
        controls["changed_series_fourth_supplied"][1])
    lo, hi = map(F, controls["recovered_scale_cube"])
    assert lo < 1 < hi and hi-lo < F(1, 500)
    base["gravity"]["control"]["length_unit"] = "uncalibrated"
    with pytest.raises(ValueError):
        metric.audit(base)


@pytest.mark.parametrize("u", [F(1, 100), F(8, 27), F(1, 2)])
def test_series_against_direct_ray(u):
    interval = metric.projected_factor(u)
    with mp.workdps(75):
        v = mp.mpf(u.numerator)/u.denominator

        def ray(x):
            return 2*mp.cos(x)/(1+mp.sqrt(1+v*mp.cos(x)**3))

        reference = F(str(mp.quad(ray, [0, mp.pi/2])))
    assert interval.lo < reference < interval.hi
    assert interval.hi-interval.lo < F("1e-21")
    assert metric.force_factor(u).hi < interval.lo < interval.hi < 1


def test_moving_scale_and_length_units():
    prior = F(0)
    for p in [F(3, 5), F(4, 5), F(13, 10)]:
        y = [17+5*metric.force_factor(p/r**3) for r in R[:3]]
        current = metric.motion_ratio(y)
        assert prior < current.lo
        prior = current.hi
        scale, predicted = metric.forecast(R, y, ("1/2", "3/2"))
        assert scale.lo <= p <= scale.hi
        # Multiplying the radial unit coordinates by 2 scales the recovered
        # cubic length by 8 and leaves the predicted ratio unchanged.
        scaled, transfer = metric.forecast([2*r for r in R], y, (4, 12))
        assert scaled == scale*8
        assert transfer == predicted


def test_affine_and_sheet_invariance_and_fourth_readout():
    values = [F(1), F(3), F(20), F(21)]
    q = metric.optical_ratio(R, values)
    transformed = [7*y + 15 - 13*r**2 for r, y in zip(R, values)]
    assert metric.optical_ratio(R, transformed) == q
    assert metric.fourth_optical(R, transformed[:3], q) == Ball(transformed[3], transformed[3])
    assert metric.motion_ratio([2, 3, 6]) == metric.motion_ratio([9, 11, 17])


def test_interior_mass_is_underdetermined():
    assert metric.mass_fraction("1/2", 1) == F(17, 64)
    assert metric.mass_fraction("1/2", 2) == F(109, 512)
    for n in (1, 2):
        interior = [metric.mass_fraction(F(i, 20), n) for i in range(21)]
        assert interior[0] == 0 and interior[-1] == 1
        assert all(a < b for a, b in zip(interior, interior[1:]))
        assert all(metric.mass_fraction(r, n) == 1 for r in R)


def test_rank_loss_or_unsupported_domain_does_not_identify_a_scale():
    with pytest.raises(ValueError):
        metric.motion_ratio([1, 1, 1])
    with pytest.raises(ValueError):
        metric.motion_ratio([1, Ball(0, 2), 3])
    with pytest.raises(ValueError):
        metric.optical_ratio(R, [2*r*r + 7 for r in R])
    with pytest.raises(ValueError):
        metric.scale_bounds(R[:3], [1, 2, 3], ("1/2", "3/2"))
    with pytest.raises(ValueError):
        metric.projected_factor("2/3")
    with pytest.raises(ValueError):
        metric.force_factor(0.1)
