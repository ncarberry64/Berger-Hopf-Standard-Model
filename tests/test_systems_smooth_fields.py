"""Independent checks against the order-16 action, transformed fields and archives."""
import json
import numpy as np
import pytest
from scipy import linalg as la

from bhsm.systems import smooth_fields as sf, triad as tr
from scripts import bhsm_fifth_third as f


def test_finite_variation_against_both_quadratic_drives():
    pytest.importorskip("jax")
    r,*_=f.fa.inputs(16)
    ts=sf.models(r)
    local=sf.smooth_local.Local(r,ts)
    G=sf.fl.gaussian(r)[0]
    state={m:tuple(np.zeros(n,complex) for n in (t.test.ix.size,t.test.ix.size,len(t.trans.diag)))
           for m,t in enumerate(ts)}
    # Isolate the double and real mean of a complex mode. A second evaluation
    # cancels the fourth-power contamination of their quadratic responses.
    d=r.response.d
    x,z=r.columns[0],r.zs[0]
    w,y=G@x,x[:d.n]*d.scale[:d.n]
    def drive(e):
        u=e*np.exp(.32j)
        return local({**state,1:(u*w,z*u*w,u*y)})
    a,b=drive(.04),drive(.02)
    with np.load(f.fc.ref.path("loads_16.npz")) as data:
        for m,p in ((2,(1,1)),(0,(-1,1))):
            j=sf.ef.PAIRS.index(p)
            force,momentum,matter=[(16*B-A)/(3*.04**2*np.exp(.32j*m))
                                  for A,B in zip(a[m],b[m])]
            raw=force+tr.frequency(r.zs,p)*momentum
            for v,ref in ((raw,data[f"loads_{j}"].sum(axis=0)),(matter,data[f"charge_{j}"])):
                assert la.norm(v-ref)<3.e-6*la.norm(ref)


def test_archive_product_coverage_and_inputs():
    for tag,keys in (("third",f.THIRD),("double",f.DOUBLE),("return",f.FIFTH)):
        a,_=f.load(16,tag)
        doc=json.loads(f.path(tag+"_16.json").read_bytes())
        assert [tuple(x["key"]) for x in doc["results"]]==list(keys)
        assert len(keys)==len(set(keys))
        for j in range(len(keys)):
            assert np.all(np.isfinite(a[f"wave_{j}"]))
            assert np.all(np.isfinite(a[f"matter_{j}"]))
        assert not doc["physical_prediction"] and not doc["stability_proved"]


def test_quintic_sign_and_polarity():
    assert len(f.FIFTH)==60 and len(f.DOUBLE)==30 and len(f.THIRD)==10
    for p in f.FIFTH:
        assert sum(np.sign(p))==1
        for q,r in sf.fo._splits(p):
            if len(q)==4:
                assert q in f.DOUBLE or q in f.fm.QUARTETS or tr.reverse(q) in f.fm.QUARTETS


def test_finite_arrays_and_handoff():
    for key in ("smooth","phase","refine","audit","handoff","regular","fine","long","mixed"):
        a,_=f.load(16,key)
        doc=json.loads(f.path(f"{key}_16.json").read_bytes())
        for j,row in enumerate(doc["results"]):
            xi=a[f"series_{j}"]
            assert np.isfinite(xi).all()
            assert np.min(xi[:,10])>0.
            if key=="phase" and row["fraction"]==1.:
                assert row["failure"] and len(xi)==row["failure"]["step"]
                continue
            assert row["failure"] is None
            assert len(xi)==round(row["circuits"]*row["steps"])+1
            if key in ("regular","fine","long","mixed"):
                assert row["endpoint_derivatives"]==7
                assert np.max(abs(xi[:,6:8]-xi[0,6:8]))<1.e-10
                assert np.min(xi[row["steps"]:,5])>.005
            if key=="handoff":
                assert 2.7e-8<xi[1,11]<3.e-8
                assert xi[1,11]<1.2*xi[3,11]


def test_first_rate_exclusion_with_free_ratios():
    from scripts import bhsm_fifth_bounds as b
    data,_=f.load(16,"return")
    box=b.test(data,[.68,1.04,.55,1.21],40)
    assert box["results"][0]["unrestricted"]>1.32e-4
    assert box["results"][1]["unrestricted"] is None
    assert box["results"][2]["mean"]<0.
    # Check a noncentral cell against explicit complex substitution.
    lo=np.array([[.78,.69]])
    hi=lo+.01
    rng=np.random.default_rng(17)
    for keys,v in ((tr.TRIPLES,data["rate3"]),(f.FIFTH,data["rate5"])):
        floor=b.lower(keys,v,data["launch"],0,lo,hi)[0]
        for _ in range(24):
            a=data["launch"]*np.r_[1.,rng.uniform(lo,hi)[0]]*np.exp(6.28j*rng.random(3))
            direct=sum(sf.ef.product(a,k)*u[0]/a[0] for k,u in zip(keys,v))
            assert direct.real>=floor
