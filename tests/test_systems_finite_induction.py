"""Finite positive resonant transport, power and truncation controls."""
import json

import numpy as np
import pytest
from scipy import linalg as la

from scripts import bhsm_finite_induction as drv
from bhsm.systems import finite_induction as fi


def report(name):
    doc = json.loads(drv.path(name).read_bytes())
    assert doc["checkpoint"] == drv.BASE and doc["inputs_sha256_lf"] == drv.prev.INPUTS
    assert not any(doc[x] for x in ("full_nonlinear_solution","encapsulation_proved",
                                    "stability_proved","physical_prediction","formal_promotion"))
    if name!="comparison":
        assert doc["source_sha256_lf"]==drv.SOURCE
        assert doc["settings"]==json.loads(json.dumps(drv.SETTINGS[name]))
    return doc["results"]


@pytest.fixture(scope="module")
def small():
    r = fi.fields(drv.inputs(),16)
    return r,fi.Brightness(r,32,3)


def test_canonical_launch_and_tangent(small):
    r,s = small
    a = np.array(report("survey")["reference"])*1.e-4
    w,l,linear = s.launch(a,4)
    assert la.norm(l-s.lift(linear))/la.norm(l)<3.e-4
    assert max(s.gram_error)<1.e-9
    assert np.min(s.sky(l))>-.001
    assert np.max(abs(l-l[::-1].conj()))<1.e-13
    # Differential of the resonant brightness equation at the origin.
    field = s.vertex(w[:,r.jx])
    assert la.norm(s.ratio*field-(r.zs-r.k)[:,None]*linear)<1.e-16
    # The logarithmic equation has the same linear response.
    log = fi.Sky(r,32,3)
    assert np.allclose(log.ratio*s.f,s.ratio,atol=1.e-12,rtol=1.e-13)


def test_full_implicit_rows_and_conservation(small):
    r,s = small
    initial = s.launch(.25*np.array(report("survey")["reference"]),20)
    st = fi.Step(s,3.)
    (w,ell,linear),it,err = st.stage(initial,tol=1.e-10)
    delta = s.extra(ell,linear)
    d = r.response.d
    left = (r.k[:,None]*w+st.scale*(w-initial[0]))@d.g.T-w@d.h.T
    left[:,r.jx] -= delta
    assert abs(left).max()<1.e-10 and it>1 and err<1.e-10
    assert la.norm(delta)>1.e-5
    v = s.vertex(w[:,r.jx])
    assert abs((ell-initial[1])/st.dt-s.advect(ell,v)-s.lift(-1j*s.ratio*v)).max()<1.e-9
    # Cumulative cyclic momentum for the infinitesimal angular flow.
    dot = s.advect(ell,v)[s.zero]
    assert abs(dot@(s.w*(s.p-s.q)/2))<1.e-12


def test_all_work_partitions():
    for name in drv.SETTINGS:
        info = report(name)
        assert max(info["gram_error"])<1.e-8
        assert info["linear"]["disagreement"]<1.e-9
        for case in info["cases"]:
            points = [case["initial_sky"]]+[z["sky"] for z in case["windows"]]
            assert case["sampled_positive"] == (min(z["floor"] for z in points)>0)
            for row in case["windows"]:
                m = row["mean"]
                total = np.sum([m["charged"],m["optical"],m["maxwell"]],axis=0)
                assert np.allclose(total,m["power"],atol=2.e-15,rtol=1.e-8)
                assert abs(sum(m["power"])*80-row["signed_work"])<1.e-15
                assert row["max_difference"]<1.e-12 and row["defect"]<2.1e-10
    assert not report("survey")["cases"][-1]["sampled_positive"]


def test_late_sign_and_response_are_distinct():
    for name in ("conservative","shorter","resolved","opposite","late"):
        c = report(name)["cases"][0]
        b = c["windows"][:14]
        assert min(x["sky"]["floor"] for x in b)>0
        assert sum(x["signed_work"] for x in b[1:6])>0
        assert sum(x["signed_work"] for x in b[11:14])<0
        for k in ("energy","angular","cyclic"):
            assert np.ptp([x["end"][k] for x in b])<2.e-10
        assert max(x["max_dipole"] for x in b[1:])<1.e-7
        start,end = b[0]["end"],b[-1]["end"]
        assert la.norm(end["shear"])<la.norm(start["shear"])
        for k in ("charged","charge","transverse"):
            assert la.norm(end[k])>la.norm(start[k])
    small,other = report("sizes")["cases"]
    assert sum(u["signed_work"] for u in small["windows"][11:14])>0
    assert small["scale"]<other["scale"]


def test_projection_limit_is_material():
    for row in report("comparison"):
        d = row["results"]
        def rate(key):
            w = d[key]["charged"]
            return np.add(w["linear"],w["relative_rate"])
        assert np.all(rate("archive")[:2]>0)
        assert np.all(rate("resonant")[:2]<0)
        assert rate("archive")[2]<0 and rate("resonant")[2]<0


def test_mean_log_force_and_transport(small):
    r,s = small
    a = np.array(report("survey")["reference"])*.5
    h = fi.MeanLog(r,32,3)
    w,b,lin = h.launch(a,20)
    v = h.vertex(w[:,r.jx])
    intensity = np.expm1(h.sky(b))*s.f
    assert np.max(abs(intensity.mean(axis=0)/s.f-b[s.zero]))<2.e-13
    delta = s.lift(h.project@intensity)
    delta[s.zero] = intensity.mean(axis=0)
    assert np.max(abs(s.extra(delta,lin*s.f)-h.extra(b,lin)))<1.e-12
    assert np.max(abs(s.advect(delta,v)[s.zero]/s.f-h.advect(b,v)[s.zero]))<1.e-12


def test_angular_resolution_and_positivity_history():
    for name in ("resolved","late","contrast","positive","bracket","between"):
        for case in report(name)["cases"]:
            assert min(x["sky"]["angle_bound"] for x in case["windows"])>0
            assert case["initial_sky"]["angle_bound"]>0
    bad = report("extended")["cases"][0]["windows"]
    assert next(x["time"] for x in bad if x["sky"]["floor"]<0)==3200
    good = report("positive")["cases"][0]["windows"]
    assert good[-1]["time"]==6560
    assert np.ptp([x["end"]["energy"] for x in good])<2.e-8
    for key in ("charged","transverse"):
        assert la.norm(good[-1]["end"][key])>2.5*la.norm(good[0]["end"][key])


def test_bracket_is_for_a_window_only():
    def late(case):
        return sum(x["signed_work"] for x in case["windows"][11:14])
    positive = report("between")["cases"][-1]
    negative = report("sizes")["cases"][-1]
    assert late(positive)>0>late(negative)
    for c in (positive,negative):
        assert sum(x["signed_work"] for x in c["windows"][1:6])>0
        assert c["windows"][-1]["gain"]["charged"]>0
    low,high = report("bracket")["cases"]
    assert late(low)>0>late(high)
