"""Independent release against the archived three circuit marks and proper-time means."""
import numpy as np
import pytest
from numpy.polynomial import legendre as leg
from scipy.interpolate import BSpline, make_interp_spline
from scripts import bhsm_exchange_audit as audit
from bhsm.systems import live_exchange as le, live_matter as lm
b=audit.b


def test_angular_derivative_and_metric_sign():
    theta=np.arange(16)*np.pi/8
    np.testing.assert_allclose(lm.derivative(np.sin(3*theta)),3*np.cos(3*theta),atol=1.e-14)
    q=np.diag([.0005,-.001,.0005])
    np.testing.assert_allclose(lm.exp4(q),np.diag(np.exp(q.diagonal())),rtol=1.e-15)


def _check_rates(series,cuts,profiles,count,degree,offset,archived,replayed):
    """Only the moving-edge sweep depends on a BLAS-backed spline solve."""
    np.testing.assert_array_equal(archived[:,:,0],replayed[:,:,0])
    np.testing.assert_array_equal(archived[:,:,2:],replayed[:,:,2:])
    np.testing.assert_array_equal(archived[:,4,1],replayed[:,4,1])
    t=series[:,0]
    b=cuts[:,:,0]
    delta=b-b[0]
    spline=make_interp_spline(t,delta,k=degree)
    v=leg.legvander(2*b-1,count-1)
    face=np.einsum("tcn,tnd->tcd",v,profiles[:,:count])[:,:,offset:offset+2]
    edge=face*np.array([-1,1,-1,1])[None,:,None]
    np.testing.assert_array_equal(replayed[:,:4,1],edge*spline.derivative()(t)[:,:,None])

    # Independently solve A c = delta densely and differentiate the basis.
    # For D = A' inv(A), the first-order speed perturbation is
    # d(A') c + D (d(delta) - dA c). Scale each term by the rounding
    # factor for the degree+1 nonzero basis functions at each knot.
    basis=BSpline(spline.t,np.eye(len(t)),degree)
    A=basis(t)
    dA=basis(t,nu=1)
    c=np.linalg.solve(A,delta)
    D=np.linalg.solve(A.T,dA.T).T
    reference=edge*(dA@c)[:,:,None]
    scale=abs(dA)@abs(c)+abs(D)@(abs(A)@abs(c)+abs(delta))
    eps=(degree+1)*np.finfo(float).eps
    limit=eps/(1-eps)*abs(edge)*scale[:,:,None]
    for rates in archived,replayed:
        np.testing.assert_array_less(abs(rates[:,:4,1]-reference),
                                     np.nextafter(limit,np.inf))


@pytest.mark.parametrize("name",["live_exchange","live_matter"])
def test_raw_history_replay(name):
    old,doc,sha=b.read("finite_time",24)
    x,d,_=b.read(name,24)
    assert d["inputs_sha256_lf"]==sha
    assert d["diagnostics"]["raw_history"]==doc["diagnostics"]["raw_history_sha256"]
    for r in d["results"]:
        n,k=r["count"],r["degree"]
        if name=="live_exchange":
            pair=[(r,le.sample(old["series"],old["cuts"],x["profiles"],n,k),"")]
        else:
            c,m=lm.sample(x["profiles"],old["cuts"],old["series"],degree=k,count=n)
            pair=[(r["matter"],c,"matter_"),(r["maxwell"],m,"maxwell_")]
        for info,(C,A,R,S),s in pair:
            np.testing.assert_allclose(C,info["change"],rtol=1.e-9,atol=1.e-19)
            np.testing.assert_allclose(A,info["impulses"],rtol=1.e-9,atol=1.e-19)
            np.testing.assert_allclose(C[:,0],C[:,1:].sum(axis=1),atol=1.e-20)
            if n in (32,96) and k==7:
                _check_rates(old["series"],old["cuts"],x["profiles"],n,k,
                             8 if s=="maxwell_" else 0,x[s+"rates"],R)
                np.testing.assert_array_equal(x[s+"storage"],S)
        if not name.endswith("matter"):
            assert -C[0,0,0]+C[1,0,1]<0<-C[2,0,0]+C[3,0,1]
            assert -C[0,1:3,0].sum()+C[1,1:3,1].sum()<0
            if n==32 and k==3:
                np.testing.assert_allclose(np.array(doc["results"][0]["change"])[6],-C[0,0,0],rtol=1.e-7)
        else:
            C,A,R,S=c
            assert C[0,0,0]<0<C[1,0,1]
            assert C[0,1:3,0].sum()>0 and C[1,1:3,1].sum()>0
            assert C[0,4,0]>0 and C[1,4,1]>0
            assert A[:,0,0,0].sum()>0
            np.testing.assert_array_equal(R[:,:,3],-m[2][:,:,3])
            assert np.max(abs(C[:2,-1]))<1.e-11


def test_sweep_rounding_check_rejects_a_changed_rate():
    old,_,_=b.read("finite_time",24)
    x,_,_=b.read("live_exchange",24)
    series,cuts,profiles=old["series"],old["cuts"],x["profiles"]
    R=le.sample(series,cuts,profiles,32,7)[2]
    for term in (0,1,2):
        changed=x["rates"].copy()
        changed[0,0,term,0]+=1.e-18
        with pytest.raises(AssertionError):
            _check_rates(series,cuts,profiles,32,7,0,changed,R)


def test_same_three_slices_as_independent_fourier_reading():
    m,_,_=b.read("live_matter",24)
    doc=b.json.loads(audit.TARGET.with_name("charged_exchange.json").read_bytes())
    ref=doc["results"]["24"]["finite"]["time"]
    actual=np.diff(m["matter_storage"][[0,64,128],:4],axis=0)
    np.testing.assert_allclose(actual,np.array(ref["intervals"])[:,:,1],atol=2.e-13)


def test_exchange_audit_and_opposite_contributions():
    raw=audit.summarize()
    assert raw==audit.TARGET.read_bytes().replace(b"\r\n",b"\n")
    doc=b.json.loads(raw)
    assert not doc["physical_prediction"] and not doc["feedback_restoration_demonstrated"]
    assert doc["checkpoint"].startswith("0717e8fd")
    for r in [*doc["results"].values(),doc["finite"]]:
        P=r["passing"]
        np.testing.assert_allclose(sum(P["sources"]),P["added"][0],rtol=1.e-9)
        assert .85<P["fractions"][0]<.92
        assert P["core"][0]<0<P["wide"][0]
        j=np.array(r["matter"])
        assert j[0,4]>0>j[1,4]
        assert j[0,1:3].sum()>0>j[1,1:3].sum()
        assert j[:,0].max()<0
    finite=doc["finite"]
    assert finite["matter_difference"]<.006 and abs(finite["passing_difference"])<.011
    assert finite["matter_transport"]["changes"]==finite["sky_transport"]["changes"]==8
    assert finite["sky_transport"]["net"]<0<finite["matter_transport"]["net"]
    assert finite["matter_endpoint"][0]>0>finite["matter_endpoint"][1]
    assert finite["release_constraints"]>1.e-7
