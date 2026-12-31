"""Clock and field controls on the unscaled hypersphere basis."""
import numpy as np
import pytest

from bhsm.systems import differential_clocks as pc, shape_return as sr
from scripts import bhsm_fourth_action as fa


@pytest.fixture(scope="module")
def compare():
    return sr.Compare(fa.inputs(16)[0])


def test_normal_shift_sign_and_lapse(compare):
    # A pure coordinate rotation is a useful control even though these rigid
    # shifts are omitted in the physical solve. It changes the angular labels,
    # leaving normal proper time independent of the two rotation rates.
    t,c = compare.sector(0)
    bg = compare.bg
    y = bg.y
    rate = np.array([0.,.27,-.13])
    b = rate*np.column_stack((np.ones_like(y),np.sqrt(y),np.sqrt(1-y)))
    basis = t.b[:,t.ix.b].transpose(0,2,1).reshape(-1,t.ix.b.stop-t.ix.b.start)
    w = np.zeros(t.ix.size,complex)
    w[t.ix.b] = np.linalg.lstsq(basis,b.ravel(),rcond=None)[0]
    np.testing.assert_allclose(basis@w[t.ix.b],b.ravel(),atol=1.e-12)
    w[t.ix.h.start] = .2
    w[t.ix.u.start] = .1
    state = {0:(w,np.zeros_like(w),np.zeros_like(c.diag))}
    clocks = pc.Clocks(compare)
    clocks.step(0.,state)
    end = clocks.step(.8,state)
    np.testing.assert_allclose(end["tau"],.8*1.2*(clocks.base+.1),atol=5.e-15,rtol=0.)
    np.testing.assert_allclose(end["drift"],np.tile(-.8*rate,(len(end["tau"]),1)),atol=1.e-12)
    matched = clocks.match(.5)
    np.testing.assert_allclose(matched["time"],.5/(1.2*(clocks.base+.1)),atol=1.e-14)
    np.testing.assert_allclose(matched["drift"],-matched["time"][:,None]*rate,atol=1.e-12)
    with pytest.raises(ValueError):
        clocks.match(2.)
    with pytest.raises(ValueError):
        clocks.step(.5,state)


def test_nonuniform_lapse_and_equal_age(compare):
    t,c = compare.sector(1)
    w = np.zeros(t.ix.size,complex)
    w[t.ix.h.start] = .04
    state = {1:(w,np.zeros_like(w),np.zeros_like(c.diag))}
    clocks = pc.Clocks(compare)
    y,phi,_ = clocks.points.T
    F = 1+.08*np.sqrt(2*y)*np.cos(phi)
    clocks.step(0.,state)
    end = clocks.step(2.,state)
    np.testing.assert_allclose(end["tau"],2*F*clocks.base,atol=5.e-15,rtol=0.)
    np.testing.assert_allclose(end["offset"],2*(F-1)*clocks.base,atol=5.e-15)
    match = clocks.match(1.)
    np.testing.assert_allclose(match["time"],1/(F*clocks.base),atol=1.e-14)
    assert np.ptp(match["time"])>.1
    assert np.max(abs(end["drift"]))==0.


def test_observables_on_original_grid(compare):
    rng = np.random.default_rng(311)
    state = {}
    def draw(n):
        return 1.e-6*(rng.normal(size=n)+1j*rng.normal(size=n))
    for m in (1,2,3):
        t,c = compare.sector(m)
        state[m] = draw(t.ix.size),draw(t.ix.size),draw(len(c.diag))
    bg = compare.bg
    i,j = np.arange(3)+4,np.array([6,30,90])
    clocks = pc.Clocks(compare, np.column_stack([bg.y[j],compare.phi[i],np.zeros(len(i))]))
    result = clocks.step(0.,state)
    s = result["scale"]
    prepared = compare.prepare(state)
    def at(name):
        values = np.fft.ifft(prepared.signals[name],axis=0,norm="forward")
        return values.reshape(compare.angles,len(bg.y),-1)[i,j].real/np.sqrt(bg.w[j,None]*s[:,None]**3)
    np.testing.assert_allclose(at("charge").ravel(),result["delta_charge"],atol=3.e-14)
    np.testing.assert_allclose(np.linalg.norm(at("shear"),axis=1),result["shear"],atol=5.e-15)
    em = np.column_stack([at("electric"),at("magnetic")])
    np.testing.assert_allclose(np.linalg.norm(em,axis=1),result["delta_em"],atol=1.e-14)
