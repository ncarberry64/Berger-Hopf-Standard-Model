"""Independent optical contractions and transport, including 3+3."""
from types import SimpleNamespace as NS

import numpy as np
from bhsm.systems import sixth_optical as so, fourth_optical as fo, triad as tr
from scripts import bhsm_sixth_base as base, bhsm_fourth_optical as old


def grid():
    zero=np.polynomial.Polynomial([0.])
    flux=NS(even=zero,odd=zero,cross=zero,signed=lambda x,y:0.*x)
    g=tr.kin.Orbits(NS(state=[None,None,None,flux],p=NS(gamma=1.5)),5,10)
    v=np.stack([g.orbit(t)[2] for t in g.times])
    return g,v


def sample(v,rng):
    def draw(*tail):
        size=(*v.shape[:-1],*tail)
        return .04*(rng.normal(size=size)+1j*rng.normal(size=size))
    q=draw(3,3)
    return draw(),q+q.swapaxes(-1,-2),draw()


def compute(g,v,waves,key,zs):
    ix=so.algebra([key])
    def vec(x):
        return x.reshape(-1,*x.shape[3:])
    h,fields=so.geometry(ix,{p:tuple(map(vec,x)) for p,x in waves.items()},vec(v))
    def empty():
        return {p:np.zeros((4,*v.shape[:-1]),complex) for p in ix.nodes}
    H,I=empty(),empty()
    for p,x in h.items():
        H[p][0]=x.reshape(v.shape[:-1])
    so.transport(g,zs,ix,H,I)
    all_I={p:w[0] for p,w in I.items()}
    e,s,inv,err=next(so.stress(ix,vec(v),fields,{p:vec(w) for p,w in all_I.items()},
                                   np.broadcast_to(g.i0,v.shape[:-1]).ravel()))
    return e.reshape(v.shape[:-1]),I[key][0],s.reshape(*v.shape[:-1],6),inv,err,H,all_I


def test_distinct_cubics_are_both_advected():
    g,v=grid()
    zs=np.array([1.04+.06j,-2.98+.03j,-1.04+.08j])
    rng=np.random.default_rng(333)
    a,b=(-2,-1,1),(-1,2,3)
    key=tuple(sorted(a+b))
    zero=tuple(0.*x for x in sample(v,rng))
    waves={p:zero for p in so.algebra([key]).lower}
    waves[a],waves[b]=sample(v,rng),sample(v,rng)
    actual=compute(g,v,waves,key,zs)
    z=[-tr.frequency(zs,a).conjugate(),tr.frequency(zs,b)]
    expected=fo.source(g,(-1,2),{(-1,):waves[a],(2,):waves[b]},z)
    for x,y in zip(actual[:3],expected[:3]):
        np.testing.assert_allclose(x,y,rtol=2.e-11,atol=2.e-12)


def test_full_stress_against_explicit_two_strings():
    g,v=grid()
    zs=np.array([1.04+.06j,-2.98+.03j,-1.04+.08j])
    rng=np.random.default_rng(3688)
    for key in ((-1,-1,-1,1,1,1),(-3,-2,-1,1,2,3)):
        ix=so.algebra([key])
        waves={p:sample(v,rng) for p in ix.lower}
        e,_,s,inv,err,H,I=compute(g,v,waves,key,zs)
        E,T,_=fo._stress(ix.nodes,ix.pairs,waves,v,slice(None),I,g.i0)
        np.testing.assert_allclose(e,E,rtol=1.e-10,atol=1.e-10)
        np.testing.assert_allclose(s,T,rtol=1.e-10,atol=1.e-10)
        assert err<1.e-11*np.max(abs(e))
        ref=old.inventory(g,key,{p:I[p] for p in ix.lower},I[key])
        np.testing.assert_allclose(g.average(inv.reshape(e.shape)),ref,rtol=1.e-10,atol=1.e-10)


def test_basis_and_product_counts():
    ix=so.algebra(base.KEYS)
    assert len(ix.out)==55 and len(ix.lower)==253
    assert len(set(ix.out)|{tr.reverse(p) for p in ix.out})==100
    assert max(abs(m) for m,_ in ix.space.values())==3
    # A fifth product can enter only as a conjugate in the independent half.
    assert {q if ix.space[q][0]==1 else tr.reverse(q) for q in ix.lower
            if len(q)==5}==set(base.f.FIFTH)
