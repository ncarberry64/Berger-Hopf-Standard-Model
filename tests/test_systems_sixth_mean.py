"""Balances, independent local reconstruction and the moving endpoint in proper time."""
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad

from scripts import bhsm_sixth_base as b, bhsm_sixth_mean as sm
from bhsm.systems import sixth_contrast as sc, sixth_proper as sp, triad as tr


def test_solved_mean_and_projection():
    mean,record,_=b.read("mean50")
    check=record["diagnostics"]
    assert not record["stability_proved"] and not record["full_nonlinear_solution"]
    assert check["solve"]["scaled"]<1.e-13
    assert max(check["maxima"]["relative_number"])<3.e-8
    assert max(check["maxima"]["relative_reconstruction"])<1.e-12
    assert max(check["maxima"]["number_relative"])<3.e-8
    assert max(check["maxima"]["transfer_relative"])<2.e-10
    np.testing.assert_allclose(mean["defect"],mean["mean"]+mean["cross"].sum(axis=1))
    for case in check["times"]+check["mixed"]:
        assert max(case["relative"])<1.e-9
        moments=case["moments"]
        cross=np.array(moments["cross"])
        np.testing.assert_array_equal(cross,cross[::-1])
        np.testing.assert_allclose(cross.sum(axis=0),-np.array(moments["mean"]),rtol=2.e-8,atol=0.)
    # A coarser angular grid gives a substantially worse independent row.
    coarse=b.read("mean21")[1]["diagnostics"]
    assert min(coarse["times"][0]["relative"])>.1
    assert min(b.read("mean29")[1]["diagnostics"]["times"][0]["relative"])>.001


def test_shape_on_one_slice_and_clock():
    """Sum physical field amplitudes before taking coframes, squares or quotients."""
    s=b.inputs()
    bg=s.r.bg
    a=s.a*np.exp(1j*np.array([.12,-.36,1.3]))/64
    t=1.031
    phi=2*np.pi*np.arange(33)/33
    def phase(p):
        return sm.weight(p,s.r.zs,a,t)*np.exp(1j*phi*sum(np.sign(p)))
    keys=list(s.fields)
    weights=np.stack([phase(p) for p in keys],axis=1)
    def total(get):
        return np.tensordot(weights,np.stack([get(s.fields[p]) for p in keys]),axes=1)
    scale=bg.S+total(lambda f:f.u).real
    vol=np.mean(scale**3,axis=0)@bg.w
    rho=scale/np.cbrt(vol/(bg.w@bg.S**3))
    h=total(lambda f:f.h).real
    mean_lapse=np.mean((1+h)*scale**4,axis=0)@bg.w/vol
    rate=sp.lapse(bg,s.fields)
    approx=sum(x*sm.weight(p,s.r.zs,a,t) for p,x in rate.items())
    np.testing.assert_allclose(mean_lapse,approx,rtol=1.e-13)
    Q=total(lambda f:f.q).real
    lam,U=np.linalg.eigh(Q)
    frame=(U*np.exp(.5*lam)[...,None,:])@U.swapaxes(-1,-2)
    measured={"shear":(Q**2).sum(axis=(-1,-2))}
    def flux(f):
        return np.stack((f.D,f.B),axis=-1)
    e=frame@(flux(bg)+total(flux).real)/rho[...,None,None]**2-flux(bg)/bg.S[:,None,None]**2
    measured["em"]=(e**2).sum(axis=(-1,-2))
    charge=0.
    for j,x in enumerate(bg.ket):
        psi=x.rows+total(lambda f:f.ket[j].rows)
        charge+=(-1)**j*((abs(psi)**2).sum(axis=(-1,-2))/rho**3
                          -(abs(x.rows)**2).sum(axis=(-1,-2))/bg.S**3)
    measured["charge"]=charge**2
    for name,parts in sc.coefficients(bg,s.fields).items():
        direct=(rho**3*measured[name]).mean(axis=0)@bg.w
        raw=sum(v*sm.weight(p,s.r.zs,a,t) for p,v in sp.complete(parts).items()).real
        np.testing.assert_allclose(raw,direct,rtol=2.e-8,atol=0.)


def test_moving_endpoint_against_independent_root():
    zs=np.array([.9+.07j])
    p,q,r=(-1,1),(-1,-1,1,1),(-1,-1,-1,1,1,1)
    n={():1.3,p:.24,q:-.47}
    c={p:.66,q:.19,r:-.18}
    age=2.6
    model=sp.primitive(c,zs,n,age)
    # Halving strength should suppress the absolute error by about 2^8.
    def error(x):
        def value(d,t):
            return sum(v*x**len(k)*np.exp(.07*len(k)*t) for k,v in d.items())
        t=brentq(lambda t:quad(lambda y:value(n,y),0.,t)[0]-age,0.,3.,xtol=1.e-14)
        real=quad(lambda y:value(n,y)*value(c,y),0.,t)[0]
        return abs(real-sum(v*x**len(k) for k,v in model.items()))
    assert 220<error(.12)/error(.06)<300


def test_phase_proof_and_prior_order():
    data,doc,_=b.read("contrast")
    prior=b.json.loads(b.f.fc.path("mean_16.json").read_bytes())["results"]["contrasts"]
    proper=b.read("proper")[1]["results"]
    bounds=b.read("bounds")[1]["results"]
    for name in ("charge","em","shear"):
        for k,old in ((2,"quadratic"),(4,"quartic")):
            x=np.array(prior[name]["difference"][old])@np.array([1,1j])
            np.testing.assert_allclose(data[f"fixed_{name}_change_{k}"],x,rtol=1.e-9,atol=1.e-24)
        assert proper[name]["interval"]["floor_ppm"]>620000
        assert bounds["moving_"+name][-1]["unresolved"]==0
        assert bounds["without_fifth_"+name][-1]["unresolved"]>0
        pct=proper[name]["runs"][0]["percent"]
        assert .4<pct<1.3
        assert abs(pct-proper[name]["runs"][0]["optical_percent"])<1.e-9
