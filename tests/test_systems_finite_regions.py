"""Check the freely released fields and contrasts against the archived trajectories."""
import json
import numpy as np
import pytest
from scipy.interpolate import make_interp_spline
from scipy.optimize import brentq
from scripts import bhsm_sixth_base as b, bhsm_region_audit as audit
from bhsm.systems import finite_regions as fr


@pytest.mark.parametrize("tag",["regions","refined","time"])
def test_finite_means_and_signs(tag):
    p,d,_=b.read("finite_"+tag,24)
    s,x=p["series"],p["cuts"]
    intervals=d["diagnostics"]["parameters"][2]
    assert len(s)==2*intervals+3 and len(x)==len(s)
    assert np.all(s[:,1]>.99) and min(s[:,10])>.9
    assert np.max(abs(s[:,4]))<1.e-12
    assert np.all(x[:,::2,1]>0) and np.all(x[:,1::2,1]<0)
    assert np.min(x[:,:,2])>.45 and np.min(x[:,:,4])>2.7
    end,first,delta=fr.means(*s[:,:2].T,x)
    np.testing.assert_allclose(d["diagnostics"]["normal_sections"],end,rtol=1.e-10)
    for k,expected in (("first",first),("change",delta)):
        np.testing.assert_allclose(np.array([v[k] for v in d["results"]]),expected,rtol=1.e-9,atol=1.e-17)
    assert np.max(delta[:2,2])<0
    assert delta[:2,4].sum()<0 and delta[2:,4].sum()>0
    assert delta[:2,5].sum()>0
    for j,info in enumerate(d["diagnostics"]["audit"]):
        row=s[intervals*j]
        # Independent, unmasked constraints retain a finite residual.
        assert 0 < max(abs(np.array(info["relative_constraints"]))) < 1.e-5
        np.testing.assert_allclose(row[7],(1+row[2])*info["light_energy"],rtol=1.e-10)
        assert abs(row[3]-info["canonical_P"])<1.e-9


@pytest.mark.parametrize("tag",["regions","refined","time"])
def test_higher_order_clock_and_moment_integration(tag):
    # Integrate on an independent spline basis, recomputing both proper-time endpoints.
    rec,doc,_=b.read("finite_"+tag,24)
    t,N=rec["series"][:,:2].T
    X=rec["cuts"]
    baseline=np.array([row["change"] for row in doc["results"]])
    for k in (5,7,9,11):
        clock=make_interp_spline(t,N,k=k).antiderivative()
        end=[brentq(lambda u: clock(u)-clock(0.)-a,0.,t[-1]) for a in (0.,2*np.pi,4*np.pi)]
        primitive=make_interp_spline(t,(X-X[0])*N[:,None,None],k=k).antiderivative()
        delta=np.diff(primitive(end),n=2,axis=0)[0]/(2*np.pi)
        assert delta[:2,2].max()<0
        assert delta[:2,4].sum()<0<delta[2:,4].sum()
        assert delta[:2,5].sum()>0
        error=abs(delta[:2,2].sum()/baseline[:2,2].sum()-1.)
        assert error < (.002 if tag=="time" else .025)


def test_history_and_relative_phase():
    p,d,_=b.read("free_drift",24)
    for r in d["results"]:
        path=p[r["tag"]]
        z=path[-1]/path[0]
        np.testing.assert_allclose(np.angle(z[2]**2/(z[0]*z[1])),r["relative_phase_change"],atol=1.e-12)
        assert abs(r["relative_phase_change"])>1.e-4
        assert r["norm_gain"]>0 and max(r["peak_strength"])<.1
    assert max(abs(p["marks16"][:,:,2]-p["marks_regional24"][:,:,2]).ravel())<1.e-5


def test_dependency_summary():
    doc=json.loads(audit.TARGET.read_bytes())
    assert audit.summarize()==audit.TARGET.read_bytes().replace(b"\r\n",b"\n")
    assert doc["checkpoint"].startswith("97edf50f")
    assert doc["results"]["24"]["radial_comparison"]==[29,30]
    assert not doc["stability_proved"] and not doc["physical_prediction"]
    for row in doc["results"].values():
        assert 0<row["percent_offset"]<20
        assert row["optical_bands"][1]>0>row["optical_narrow"][1]
        assert row["inventory_gap"]["shortfall"]>0
        assert min(row["scale_shear"])>0
        assert max(row["population"])<1.e-6
