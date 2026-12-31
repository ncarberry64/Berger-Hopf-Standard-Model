"""Full flight sky against independent signed transport and exact stress."""
from types import SimpleNamespace as NS

import numpy as np
from scipy.linalg import expm_frechet

from bhsm.systems import smooth_sky, timing_kinetic as kin, triad


def setup_sky(order=4,steps=12):
    poly = np.polynomial.Polynomial
    flux = NS(even=poly([0.,.01]),odd=poly([.003]),cross=poly([.025]),
              signed=lambda a,b:.01*(a*a+b*b)+.003*(a-b)+.025*a*b)
    d = NS(m=3,pairs=2,q=slice(1,5),r=7,g=np.eye(14),scale=np.linspace(1.,2.,14))
    resp = NS(state=[None,None,None,flux],p=NS(gamma=1.5),d=d,orders=(0,0,0,2))
    grid = kin.Orbits(resp,order,steps)
    r = NS(response=resp,orders=(3,0,order,steps))
    sky = smooth_sky.Transport(r,grid,samples=14)
    rng = np.random.default_rng(2297)
    def random(*shape):
        return .012*(rng.normal(size=shape)+1j*rng.normal(size=shape))
    waves = {m:random(40) for m in range(4)}
    waves[0] = waves[0].real
    log = random(4,*sky.shape)
    log[0] = log[0].real
    return sky,waves,log


def test_full_signed_advection():
    sky,waves,log = setup_sky()
    g = sky.grid
    z = np.stack([g.orbit(t)[0] for t in g.times])
    h,q,beta = sky.motion(waves)
    h.fill(0)
    q.fill(0)
    beta.fill(0)
    h[0] = .008*abs(z)**2
    h[1] = .01j*z
    h[2] = (.023-.01j)*z*z
    log[0] = .007*g.p
    for m in (1,2,3):
        log[m] = (.023+.018j)*z**m*(g.p-g.q)
    coeff = lambda x,m:x[m] if m>=0 else x[-m].conj()
    source = np.zeros_like(log)
    for m in range(4):
        key = (m,0)
        source[m] = g.direct(g.jet(h[m],key),key)/g.i0
    np.testing.assert_allclose(sky.drive((h,q,beta)),-1j*source,atol=1.e-13)
    for a in range(-3,4):
        for b in range(-2,3):
            if not 0<=a+b<=3:
                continue
            j,k = g.jet(coeff(log,a),(a,0)), g.jet(coeff(h,b),(b,0))
            # The compression term is already in the drive for log brightness.
            source[a+b] += g.advect(j,(a,0),k,(b,0))-4*j[0]*k[1]
    rate,_ = sky.evaluate(log,(h,q,beta))
    np.testing.assert_allclose(rate,-1j*source,rtol=1.e-11,atol=1.e-13)
    h.fill(0)
    rate,extra = sky.evaluate(log,(h,q,beta))
    np.testing.assert_array_equal(rate,0.)
    assert np.linalg.norm(extra[1])>0.


def test_motion_and_linear_load():
    sky,waves,log = setup_sky()
    grid = sky.grid
    d = grid.response.d
    h,q,beta = sky.motion(waves)
    linear = sky.linear(log)
    ix = triad.df.sections([3,3,4,4,0,0,0,0])
    f = np.zeros(14,complex)
    f[d.r:d.r+d.m] = waves[1][ix.h]
    f[d.r+d.m:] = waves[1][ix.b]
    f[d.q] = waves[1][ix.q]
    for j,t in enumerate(grid.times):
        z,_,v = grid.orbit(t)
        H,Q,B = kin.geometry(grid.response,f/d.scale,z,False)
        np.testing.assert_allclose(h[1,j],H,atol=1.e-14)
        np.testing.assert_allclose(q[1,j],Q,atol=1.e-14)
        np.testing.assert_allclose(beta[1,j],kin.dot(v,B),atol=1.e-14)
    i1 = grid.i0*log[1]
    base = NS(first=i1,lapse=i1,terms={},brightness=i1,
              stress=-.5*kin.outer(sky.v,sky.v)*i1[...,None,None])
    ref = kin.project(grid,[base])[0][:,1]/d.scale
    rows = np.r_[d.r:len(ref),d.q.start:d.q.stop]
    np.testing.assert_allclose(linear[1],ref[rows],atol=1.e-14)
    for m in (0,2,3):
        basis = triad.db.basis((m,0),3)
        ix = triad.df.sections([3,3,len(basis.omega),len(basis.kappa),0,0,0,0])
        case = NS(test=NS(ix=ix),basis=basis,key=(m,0),wave=waves[m])
        triad.motions(grid,[case])
        for val,want in zip((h[m],q[m],beta[m]),case.motion,strict=True):
            np.testing.assert_allclose(val,want,atol=1.e-14)


def test_finite_hamiltonian_and_pressure():
    # Reassemble the full load using the pre-existing direct Hessian.
    # Compare with the exact exponential and its Frechet derivative at
    # every grid sample independently of the Taylor recurrence.
    sky,waves,log = setup_sky(2,10)
    grid = sky.grid
    motion = sky.motion(waves)
    rate,extra = sky.evaluate(log,motion)
    h,q,beta = map(sky.values,motion)
    I = grid.i0*np.exp(sky.values(log))
    lap,ham = np.empty_like(I),np.empty_like(I)
    stress = np.empty((*I.shape,6))
    for idx in np.ndindex(I.shape):
        v = sky.v[idx[1:]]
        vv = np.outer(v,v)
        mat,dm = expm_frechet(-q[idx],vv)
        L = np.sqrt(v@mat@v)
        ham[idx] = (1+h[idx])*L-beta[idx]-1
        lap[idx] = I[idx]*L-grid.i0[idx[-2:]]
        t = .5*(grid.i0[idx[-2:]]*vv-I[idx]*(1+h[idx])*dm/L)
        stress[idx] = [t[0,0],t[1,1],t[2,2],2*t[0,1],2*t[0,2],2*t[1,2]]
    np.testing.assert_allclose(rate,sky._transport(log,ham),atol=1.e-13,rtol=1.e-12)
    full = [np.fft.fft(f,axis=0)/sky.samples for f in (lap,I-grid.i0,stress)]
    linear = sky.linear(log)
    for m in (0,2,3):
        basis = triad.db.basis((m,0),3)
        load,direct,_,_ = triad.kernel(grid,basis,[tuple(f[m] for f in full)])
        v = waves[m][3:3+len(direct)]
        np.testing.assert_allclose(linear[m]+direct@v+extra[m],load[0],
                                   atol=1.e-13,rtol=1.e-12)
