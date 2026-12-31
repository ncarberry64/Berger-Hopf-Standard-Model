"""Independent fifth-order transport, tensor and third-harmonic checks."""
from collections import Counter
from functools import lru_cache
from itertools import product
from types import SimpleNamespace as NS

import numpy as np
from scipy.linalg import expm_frechet

from bhsm.systems import fourth_optical as optical, timing_kinetic as kin, triad


def _grid():
    zero = np.polynomial.Polynomial([0.])
    flux = NS(even=zero, odd=zero, cross=zero, signed=lambda a,b: 0.*a)
    return kin.Orbits(NS(state=[None,None,None,flux], p=NS(gamma=1.5)), 6, 14)


def _parts(key):
    """Split by multiplicities, independently of the production generator."""
    counts = Counter(key)
    for numbers in product(*(range(n+1) for n in counts.values())):
        if 0 < sum(numbers) < len(key):
            a = Counter(dict(zip(counts, numbers, strict=True)))
            yield tuple(a.elements()), tuple((counts-a).elements())


def _pack(t):
    cross = [t[...,i,j]+t[...,j,i] for i,j in ((0,1),(0,2),(1,2))]
    return np.concatenate((np.diagonal(t,axis1=-2,axis2=-1),np.stack(cross,axis=-1)),axis=-1)


def test_third_spatial_harmonic():
    grid = _grid()
    for sign in (1,-1):
        key = (3*sign,0)
        e = np.exp(1j*sign*grid.times[:,None,None])
        a,b = grid.a*e,grid.b/e
        z = a+b
        _, k, dp, dq = grid.jet(z**3,key)
        kt = sign*3*z**2*(a-b)
        np.testing.assert_allclose(k,kt,atol=1.e-12)
        for actual,x in ((dp,grid.p),(dq,grid.q)):
            np.testing.assert_allclose(actual,1.5*z**2*(a/(1+x)-b/(1-x)),atol=1.e-12)
        w = sign*3.02+.04j
        np.testing.assert_allclose(grid.invert(w*z**3-kt,key,w),z**3,atol=1.e-12)


def test_fifth_signed_transport_and_projection():
    grid = _grid()
    v = np.stack([grid.orbit(t)[2] for t in grid.times])
    grid.response.d = NS(m=3,pairs=2,q=slice(1,5),r=7,g=np.eye(14),scale=np.linspace(1.,2.,14))
    grid.response.orders = (0,0,0,2)
    zs = np.array([1.04+.06j,-2.98+.03j,-1.04+.08j])
    rng = np.random.default_rng(254)
    zero = np.zeros(v.shape[:-1],complex)
    strain = np.zeros((*v.shape,3),complex)

    def space(p):
        return (sum(1 if j>0 else -1 for j in p),0)

    for key in ((-1,-1,1,1,1),(-3,-1,1,2,3)):
        # Pure lapse forcing at all four lower orders. Recompute jets
        # recursively so the check is independent of streaming order.
        h = {p:.004*(rng.normal(size=zero.shape)+1j*rng.normal(size=zero.shape))
             for p,_ in _parts(key)}
        motion = {p:(value,strain,zero) for p,value in h.items()}

        @lru_cache(None)
        def expected(p):
            m = space(p)
            f = grid.direct(grid.jet(h[p],m),m) if p!=key else zero.copy()
            for a,b in _parts(p):
                f += grid.advect(grid.jet(expected(a),space(a)),space(a),
                                 grid.jet(h[b],space(b)),space(b))
            return grid.invert(f,m,triad.frequency(zs,p))

        lower = {}
        raw = optical.source(grid,key,motion,zs,lower=lower)
        ref = expected(key)
        assert lower.keys()==h.keys()
        for p in h:
            np.testing.assert_allclose(lower[p],expected(p),atol=2.e-12,rtol=1.e-11)
        factor = ref+sum(expected(a)*h[b] for a,b in _parts(key))
        stress = -.5*factor[...,None,None]*kin.outer(v,v)
        for actual,want in zip(raw[:3],(ref,ref,_pack(stress)),strict=True):
            np.testing.assert_allclose(actual,want,atol=2.e-12,rtol=1.e-11)
        assert raw[-1]<1.e-11
        result = NS(first=ref,brightness=ref,lapse=ref,terms={},stress=stress)
        np.testing.assert_allclose(optical.primary_load(grid,raw),
                                   kin.project(grid,[result])[0][:,1],atol=1.e-12,rtol=1.e-11)


def test_fifth_noncommuting_strain():
    # Extract a^2 b^3 by independent contour quadrature on the full
    # exponential and its Frechet derivative, holding the brightness fixed.
    key = (-2,-2,1,1,1)
    rng = np.random.default_rng(157)
    v = np.array([2.,-1.,2.])/3
    ones = np.ones((1,1))
    grid = NS(x=ones,i0=ones,steps=1,times=[0.],orbit=lambda t:(None,None,v[None,None,:]),
              jet=lambda f,k:f,direct=lambda g,k:np.zeros_like(g),
              advect=lambda *args:0.,invert=lambda f,k,w:f)
    motion = {}
    for p,_ in _parts(key):
        scale = .08**len(p)
        q = scale*rng.normal(size=(3,3))
        motion[p] = (scale*rng.normal()*ones[None],(.5*(q+q.T))[None,None,None],0.*ones[None])
    lapse,bright,stress,trace = optical.source(grid,key,motion,[1+.02j,-3+.05j])
    length,derivative = 0.,0.
    n = 16
    for a,b in product(np.exp(2j*np.pi*np.arange(n)/n),repeat=2):
        coeff = {p:a**p.count(-2)*b**p.count(1) for p in motion}
        h = sum(t*motion[p][0].item() for p,t in coeff.items())
        q = sum(t*motion[p][1][0,0,0] for p,t in coeff.items())
        mat,dm = expm_frechet(-q,np.outer(v,v))
        l = np.sqrt(v@mat@v)
        weight = a**-2*b**-3/n**2
        length += weight*l
        derivative -= weight*.5*(1+h)*dm/l
    np.testing.assert_allclose(bright,0.,atol=1.e-15)
    np.testing.assert_allclose(lapse.item(),length,atol=1.e-13,rtol=1.e-10)
    np.testing.assert_allclose(stress[0,0,0],_pack(derivative),atol=1.e-13,rtol=1.e-10)
    assert trace<1.e-15


def test_reflected_kernel_matches_all_times():
    # A third spatial harmonic changes sign at the reflected passage.
    # Check both the projected force and the linear resonant blocks without
    # imposing any reflection on the independently sampled columns.
    grid = _grid()
    rng = np.random.default_rng(275)
    def field(*tail):
        shape = (grid.steps,*grid.x.shape,*tail)
        return rng.normal(size=shape)+1j*rng.normal(size=shape)
    e,p,t = field(),field(),field(6)
    weights = grid.weights.ravel()
    for m in (2,3):
        basis = triad.db.basis((m,0),4)
        load,_,blocks,k = triad.kernel(grid,basis,[(e,p,t)])
        ns = basis.count
        end = ns+len(basis.omega)
        rhs = np.zeros_like(load[0])
        samples = []
        for j,tau in enumerate(grid.times):
            f,_,tt = triad.optics._columns(grid,basis,tau)
            samples.append(f)
            rhs[:ns] += f[:,:ns].conj().T@(weights*e[j].ravel())
            rhs[ns:end] += f[:,ns:end].conj().T@(weights*p[j].ravel())
            rhs[end:] += np.einsum("nki,ni,n->k",tt.conj(),t[j].reshape(-1,6),weights)
        np.testing.assert_allclose(load[0],rhs/grid.steps,atol=1.e-12)
        for freq,block in zip(k,blocks,strict=True):
            phase = np.exp(-1j*freq*grid.times)
            coeff = np.einsum("t,tnk->nk",phase,np.stack(samples))/grid.steps
            weight = freq*(4*grid.i0+grid.x*grid.dx+grid.y*grid.dy)-m*grid.dx
            ref = coeff.conj().T@((weights*weight.ravel())[:,None]*coeff)
            np.testing.assert_allclose(block,ref,atol=1.e-12,rtol=1.e-11)
