"""Checks independent of the archived trajectory and its producer."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.interface.aether_forward_c2_weyl_riccati import _map
from bhsm.systems import carrier_response as carrier

ROOT = Path(__file__).resolve().parents[1]


def inputs():
    g, p = [json.loads((ROOT / name).read_bytes(), parse_float=str)
            for name in (carrier.GAUGE, carrier.PARTICLE)]
    return g, p, p["inputs"][carrier.GAUGE].lower()


def test_preassigned_response_on_both_printed_representations():
    result = carrier.audit(*inputs())
    assert result["short_constant_profile_factor"] == "9/16"
    assert Q(result["gauge_minus_even"]) > Q("0.000087")
    split, full = (result[name] for name in ("split_radius", "full_rows"))
    assert Q(split["even_error_over_even_norm"][1]) < Q("5e-9")
    assert Q("3e-6") < Q(full["even_error_over_even_norm"][0]) < Q("4e-6")
    assert Q(result["witness_cosine"][0]) > Q("0.9999")
    assert Q(result["full_odd_on_unit_split_witness"][0]) > Q("6e-6")
    assert max(map(abs, map(Q, result["full_gauge_on_unit_split_witness"]))) < Q("6e-12")


@pytest.mark.parametrize("suffix", ["", "_radius_part"])
def test_exact_null_direction_and_extremum(suffix):
    records = carrier.channels(*inputs())
    raw = carrier.rows(records, suffix)
    t = carrier.rows(records, "_duration_part")[0]
    w, _ = carrier.project(raw, t, Q(9, 16))
    g, p, m = raw
    assert sum(x*y for x, y in zip(g, w)) == sum(x*y for x, y in zip(t, w)) == 0
    assert sum((a-b)*x for a, b, x in zip(p, m, w)) == 2*sum(x*x for x in w) > 0
    # Independent dual check. The removed component is a combination of t and g.
    diff = [(a-b)/2-x for a, b, x in zip(p, m, w)]
    det = t[0]*g[1]-t[1]*g[0]
    assert det
    r = (diff[0]*g[1]-diff[1]*g[0])/det
    s = (t[0]*diff[1]-t[1]*diff[0])/det
    assert all(d == r*a+s*b for d, a, b in zip(diff, t, g))


@pytest.mark.parametrize("mismatch", ["clock", "spin", "domain", "pair", "fiber", "authority"])
def test_mismatches(mismatch):
    g, p, digest = inputs()
    block = p["particle_fiber_Calderon_attachment"]
    plus = block["chiral_carrier_responses"]["plus"]
    if mismatch == "clock":
        plus["proper_duration"] = "1"
    if mismatch == "spin":
        plus["chirality"] = -1
    if mismatch == "domain":
        plus["terminal_load_or_jet_inserted"] = True
    if mismatch == "pair":
        digest = "0"*64
    if mismatch == "fiber":
        block["attached_particle_fibers"][0]["slot"] = 1
    if mismatch == "authority":
        g["carrier"]["nonlinear_exact_family_authority"] = True
    with pytest.raises(ValueError):
        carrier.audit(g, p, digest)


def _history(duration, levels):
    def reading(sign):
        result = None
        for w in reversed(levels):
            result = _map(result, -mp.log(w), duration/len(levels),
                          channel="product_Dirac" if sign else "scalar",
                          value=1.5 if sign else 4, z=-1, chirality=sign)
        return result
    return reading(0), (reading(1)+reading(-1))/2


def test_short_segment_and_profile_counterexample():
    # At fixed normalized time a nonconstant shape can affect the leading term.
    with mp.workdps(50):
        t = mp.mpf("1e-7")
        r = mp.mpf(9)/16
        dg, dm = (mp.diff(lambda x: _history(t, [mp.exp(x)])[i], 0) for i in (0, 1))
        assert abs(dm/dg-r) < mp.mpf("1e-13")
        dg, dm = (mp.diff(lambda x: _history(t, [1, 2*mp.exp(x)])[i], 0) for i in (0, 1))
        assert abs(dm/dg-r) > mp.mpf("0.01")
        g, m = _history(t, [1, 2])
        # Two equal segments, inverse radii 1,2. Integral of the defect is 9/64.
        assert abs((m - r*g - (1-r)*mp.coth(t))/t + mp.mpf(9)/64) < mp.mpf("1e-12")
        assert g > m


def test_varying_profile_correction_by_conormal_quadrature():
    # Independent fundamental solutions normalized by their initial values.
    from math import cosh, sinh, sqrt
    from scipy.integrate import quad

    durations, levels = (0.2, 0.7, 0.1), (1.0, 3.0, 0.5)
    r = 9/16

    def back(index, length, mode, endpoint):
        value, flux = endpoint
        w = mode*1.5*levels[index] if mode in (-1, 1) else 0
        k = sqrt(1+w*w+(4*levels[index]**2 if mode == 2 else 0))
        c, s = cosh(k*length), sinh(k*length)
        v = value*c+(flux+w*value)*s/k
        return v, k*s*value+(flux+w*value)*c-w*v

    # Flux is minus the outward-in-time derivative minus signed W times value.
    modes = (1, -1, 2, 0)
    end = [[(0, 1)]*4]
    for i in (2, 1, 0):
        end.insert(0, [back(i, durations[i], m, point) for m, point in zip(modes, end[0])])

    def integrand(i, remaining):
        data = [back(i, remaining, m, point) for m, point in zip(modes, end[i+1])]
        p, n, g, z = [f/v for v, f in data]
        up, un, ug, uz = [v[0]/v0[0] for v, v0 in zip(data, end[0])]
        weight = sqrt(up*un)*ug**r*uz**(1-r)
        return weight*(r*(1-r)*(g-z)**2-((n-p)/2-1.5*levels[i])**2)

    total = sum(quad(lambda s: integrand(i, s), 0, width, epsabs=1e-12)[0]
                for i, width in enumerate(durations))
    p, n, g, z = [f/v for v, f in end[0]]
    assert abs(total) > 0.01
    assert abs(total-((p+n)/2-r*g-(1-r)*z)) < 1e-12


def test_positive_gap_even_for_large_jumps():
    for levels in ([1], [5, 1, 2], [1, 7, 1, 3], [1, 1, 8]):
        g, m = _history(mp.mpf("0.7"), levels)
        assert g > m
