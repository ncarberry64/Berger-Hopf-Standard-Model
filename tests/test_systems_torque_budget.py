"""Check signs, moving sweeps, retarded source terms and an independent proper clock."""
import json
from pathlib import Path
import numpy as np
import pytest
from scripts import bhsm_torque_budget as driver
from bhsm.systems import torque_budget as tb, return_exchange as re

ROOT=Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def read(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def test_canonical_stationary_and_translation():
    # J = 2+y+a, F = -w a y(1-y), T = 2w a y.
    # A moving y boundary follows volume 1+a(2y-1).
    p=(-1,1)
    z=np.array([1+.02j,-3+.017j,-1+.013j])
    w=2*z[0].imag
    coeff={k:np.zeros((8,12),complex) for k in tb.tc.MEANS}
    coeff[()][0,-1]=1
    coeff[()][0,0]=2.5
    coeff[()][1,0]=.5
    coeff[p][1,-1]=1
    coeff[p][0,0]=1
    coeff[p][[0,2],2]=np.array([-1,1])*w/6
    coeff[p][:2,4]=w
    a=.18
    u=a*(1-a)
    for high in (True,False):
        parts,_=tb.region(tb.boundary(coeff,a,high),coeff,z,high)
        s=-1 if high else 1
        assert abs(parts[p][0,0]-(a if not high else 1-a)-s*u*(2+a))<1.e-14
        assert abs(parts[p][1,0]-s*u)<1.e-14
        assert abs(parts[p][2,0]-s*u*(2+a))<1.e-14
        assert abs(parts[p][3,0]-(a*a if not high else 1-a*a))<1.e-14
        assert max(abs(v[-1,0]) for v in parts.values())<1.e-14


@pytest.mark.parametrize("n,k",[(16,50),(24,62)])
def test_independent_flight_transport(n,k):
    sky,doc,h=driver.b.read(f"torque{k}",n)
    x=sky["profiles"]
    old=driver.b.read(f"passing{k}",n)[0]["profiles"]
    np.testing.assert_allclose(x[:len(old),:,:2],old[:,:,[5,6]],atol=1.e-9,rtol=3.e-11)
    assert max(abs(x[:,0,[2,3]].ravel()))<5.e-13
    assert doc["diagnostics"]["max_split_error"]<1.e-12
    np.testing.assert_allclose(x[0,0,:2],[-5,5],atol=1.e-10)
    b=read("torque_budget")
    assert b["hashes"][f"torque{k}"]==h
    w=b["results"][str(n)]["weak"]
    assert max(w["8"]["absolute"])<1.e-11
    if n==24:
        assert max(w["44"]["absolute"])<5.e-15


@pytest.mark.parametrize("n",["16","24"])
@pytest.mark.parametrize("count",["56","72"])
def test_recombination_and_weak_signs(n,count):
    doc=read("torque_budget")["results"][n]["resolutions"][count]
    r=doc["regions"]
    for key in ("change","impulses","split","split_impulses"):
        whole=sum(np.array(r[k][key]) for k in ("high","low","band_high","band_low","outside"))
        np.testing.assert_allclose(whole,r["whole"][key],atol=2.e-16)
    for label in ("high","low","narrow","wide","bands","whole"):
        x=np.array(r[label]["change"])
        np.testing.assert_allclose(x[0],x[1:].sum(axis=0),atol=2.e-17)
        assert abs((x[3,0] if x.ndim==2 else x[3])-sum(r[label]["split"]))<1.e-17
        if x.ndim==2:
            assert x[3,1]==0
    for label,sg in (("narrow","negative"),("bands","positive"),("wide","positive")):
        cert=doc["certificates"][label]
        assert cert["tests"]["transfer"]["status"]==sg
        assert cert["tests"]["amount"]["status"]==sg
        assert cert["relative_defect"]["relative"]<=(.0001 if n=="24" else .05)
    assert doc["certificates"]["low"]["tests"]["amount"]["status"]=="both signs"
    assert doc["certificates"]["bands"]["tests"]["torque"]["status"]=="both signs"


def test_clock_terms_and_exact_full_impulse():
    p=(-1,1)
    zs=np.array([1+.01j,-3+.002j,-1+.003j])
    a=np.array([.3,.0,.0])
    N={x:0. for x in tb.tc.MEANS}
    N[()],N[p]=1.2,.13
    data={x:np.array([float(x==p)]) for x in tb.tc.KEYS}
    w,C=re.proper_series(data,zs,N,a)
    T=4*np.pi/N[()]
    exp=np.exp(.02*T)
    exact=a[0]**2*exp-a[0]**4*exp*(exp-1)*N[p]/N[()]
    np.testing.assert_allclose((np.exp(4*np.pi*w)@C).real,exact,atol=1.e-16)
    answers=tb.impulses(tb.sp.complete(data),zs,N,a)
    np.testing.assert_allclose(answers.sum(0),exact-a[0]**2,atol=1.e-16)


def test_resolved_returns_and_long_mixture_tests():
    d=read("return_exchange")
    for n in ("16","24"):
        for count in ("56","72"):
            r=d["results"][n][count]
            assert r["proofs"]["crossing_above_four_fifths"]["floor"]>0
            for key in ("pass_pair","matter_pair"):
                a=r["paths"][key]
                assert a["reversals"]==8 and min(a["positive"],a["negative_magnitude"])>1.e-4
                assert abs(a["positive"]-a["negative_magnitude"]-a["net"])<2.e-15
            assert r["paths"]["pass_pair"]["net"]<0
            assert r["paths"]["matter_rate"]["net"]>0>r["change"][-2]
            if n=="24" and count=="72":
                for name in ("inner_out","exterior_in","narrow_loss","narrow_torque_loss"):
                    assert r["proofs"][name+"_extended"]["pairs"]==194
