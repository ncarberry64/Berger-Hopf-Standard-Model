"""Independent checks on the radius and two-latitude tests."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems import skin_stability as skin


def records():
    folder = Path(__file__).resolve().parents[1]/"artifacts"
    return tuple(json.loads((folder/f"BHSM_aether_post_cut_{name}.json").read_bytes())
                 for name in ("child_cap_reconstruction_v15_46",
                              "self_similar_persistence_v15_47"))


def test_material_moments_and_rotor_density():
    with mp.workdps(46):
        def mean(order):
            def value(x):
                sigma = -mp.mpf(".5")+2*x/mp.pi-mp.sin(4*x)/(2*mp.pi)
                return 24*(mp.sin(x)*mp.cos(x))**3*(1-4*sigma**2)**order
            return mp.quad(value, [0, mp.pi/4])
        t = mp.root(5, 3)
        a = mean(1)
        R = mp.sqrt(7/t)
        inertia = (2*mp.pi**2)**2*R**7*6*a/24
        local_fr = 3*(mp.mpf(".5")/inertia)**2
        for interval, v in zip(skin.moments(), (a, mean(2)-a*a, local_fr*48/t), strict=True):
            assert interval.lo < Q(str(v)) < interval.hi


def test_analytic_signs_and_contrast():
    y, d = sp.symbols("y d", positive=True)
    u = y**7/(1+d*y**3)
    assert sp.simplify(sp.diff(u, y, 2)-y**5*(42+36*d*y**3+12*(d*y**3)**2)/(1+d*y**3)**3) == 0
    f = 4*y+5*y**4+u.subs(d, 5)
    assert sp.simplify(7*f.subs(y, 1)-f.diff(y).subs(y, 1)-39-sp.Rational(5, 12)) == 0
    b = skin.moments()[2]
    assert skin.mismatch(skin.box("1/2"), b).lo > 0
    assert skin.mismatch(skin.box("2"), b).hi < 0


def test_saved_trace_threshold_and_equality_in_the_projection():
    cap, scan = records()
    report = skin.audit(cap, scan)
    assert not report["bounded_nonconstant_cycle_for_any_nonnegative_shear"]
    assert not report["adaptive_surface_stability_decided"]
    assert not report["physical_particle_radius_selected"]
    intervals = report["bounds"]
    assert Q(intervals["initial_RMS_rate_lower_bound"][0]) > Q("0.61356")
    with mp.workdps(40):
        a = 11264/(1575*mp.pi**2)
        b = 25/(7**7*(mp.pi**4*a/6)**2)
        def G(y, d):
            return 15-24*y+a*(4*y+5*y**4+b*y**7/(1+5*y**3))+d*y**7
        y, d = mp.findroot((G, lambda r, s: mp.diff(lambda w: G(w, s), r)), (".88", "3.4"))
        assert abs(G(y, d)) < mp.mpf("1e-35")
        assert G(y, d*mp.mpf(".99")) < 0 < G(y, d*mp.mpf("1.01"))
        for key, x in (("tangency_y", y), ("critical_shear_coefficient", d)):
            lo, hi = map(Q, intervals[key])
            assert lo < Q(str(x)) < hi
    cap["reconstructed_child_cap_Cauchy_data"]["FR_charge"] = 0
    with pytest.raises(ValueError):
        skin.audit(cap, scan)
