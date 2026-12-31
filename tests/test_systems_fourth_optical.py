"""Optical mixed derivatives against the stored algebra and a commuting case."""
from collections import Counter
from math import factorial
from types import SimpleNamespace as NS
from unittest.mock import patch

import numpy as np
import pytest

from bhsm.systems import fourth_optical as fourth, timing_kinetic as kin, triad, triad_optical


def grid_and_data():
    zero = np.polynomial.Polynomial([0.])
    flux = NS(even=zero,odd=zero,cross=zero,signed=lambda a,b:0.*a)
    grid = kin.Orbits(NS(state=[None,None,None,flux],p=NS(gamma=1.5)),6,14)
    v = np.stack([grid.orbit(t)[2] for t in grid.times])
    rng = np.random.default_rng(425)
    def motion():
        def field(*tail):
            shape = (*v.shape[:-1],*tail)
            return .008*(rng.normal(size=shape)+1j*rng.normal(size=shape))
        q = field(3,3)
        return field(),q+q.swapaxes(-1,-2),field()
    return grid,v,motion


def pack(t):
    cross = np.stack([t[...,i,j]+t[...,j,i] for i,j in ((0,1),(0,2),(1,2))],axis=-1)
    return np.concatenate((np.diagonal(t,axis1=-2,axis2=-1),cross),axis=-1)


@pytest.mark.parametrize("key", [(-1,1),(2,2),(-2,1,1),(-3,1,2)])
def test_stress_agrees_with_flow(key):
    grid,v,draw = grid_and_data()
    zs = np.array([1.04+.06j,-2.98+.03j,-1.04+.08j])
    h,q,beta = (np.stack(cols) for cols in zip(draw(),draw(),draw()))
    with patch.object(triad_optical,"_first_fields",return_value=(v,h,q,beta)):
        flow = triad_optical.Flow(grid,[None]*len(zs),zs)
    motion = {(j,):(x.h,x.q,x.h+x.l-x.g[0]) for j,x in flow.first.items()}
    if len(key)==2:
        expected = flow.second(key)[:3]
    else:
        pairs = {}
        for p,_ in fourth._splits(key):
            if len(p)==2:
                motion[p] = draw()
                pairs[p] = NS(key=triad_optical._spatial(p),z=triad.frequency(zs,p),motion=motion[p])
        ref = flow.cubic(key,pairs)
        expected = ref.lapse,ref.brightness,pack(ref.stress)
    lower = {}
    actual = fourth.source(grid,key,motion,zs,lower=lower)
    for a,b in zip(actual[:3],expected,strict=True):
        np.testing.assert_allclose(a,b,rtol=1.e-11,atol=1.e-10)
    assert actual[-1]<1.e-10
    assert set(lower)=={a for a,b in fourth._splits(key)}
    for p,x in lower.items():
        b = flow.first[p[0]].b if len(p)==1 else flow._complete(p,pairs[p]).b
        np.testing.assert_allclose(x,b,rtol=1.e-11,atol=1.e-11)


@pytest.mark.parametrize("key", [(-2,-2,1,1),(-2,-1,1,3)])
def test_commuting_quartet(key):
    # Synthetic Q=qI. L=exp(-q/2), the contracted exponential derivative
    # reduces to -L vv^T/2. Cancel the lower Hamiltonian with the shifts.
    grid,v,draw = grid_and_data()
    qs = {i:draw()[0] for i in set(key)}
    def length(p):
        return np.prod([(-.5*qs[i])**m/factorial(m) for i,m in Counter(p).items()],axis=0)
    zero = np.zeros(v.shape[:-1],complex)
    motion = {}
    for p,_ in fourth._splits(key):
        q = qs[p[0]] if len(p)==1 else zero
        motion[p] = zero,q[...,None,None]*np.eye(3),length(p)
    zs = np.array([1.04+.06j,-2.98+.03j,-1.04+.08j])
    lower = {}
    lapse,bright,stress,trace = fourth.source(grid,key,motion,zs,lower=lower)
    expected = grid.invert(grid.direct(grid.jet(length(key),kin.O),kin.O),kin.O,triad.frequency(zs,key))
    assert max(np.max(abs(x)) for x in lower.values())<1.e-13
    np.testing.assert_allclose(bright,expected,atol=1.e-15,rtol=1.e-11)
    np.testing.assert_allclose(lapse,expected+grid.i0*length(key),atol=1.e-15,rtol=1.e-11)
    np.testing.assert_allclose(stress,pack(-.5*lapse[...,None,None]*kin.outer(v,v)),
                               atol=1.e-15,rtol=1.e-11)
    assert trace<1.e-15


@pytest.mark.parametrize("key",[(-1,-1,1,1),(-3,-1,1,2)])
def test_nested_advection_at_fourth_order(key):
    # Pure first-order lapse. Every term in the fourth-order brightness
    # follows from three successive advections of the first-order response.
    grid,v,draw = grid_and_data()
    h = {i:draw()[0] for i in set(key)}
    zero = np.zeros(v.shape[:-1],complex)
    motion = {p:(h[p[0]] if len(p)==1 else zero,
                 np.zeros((*v.shape,3),complex),zero)
              for p,_ in fourth._splits(key)}
    zs = np.array([1.04+.06j,-2.98+.03j,-1.04+.08j])
    def expected(p):
        m = triad_optical._spatial(p)
        if len(p)==1:
            f = grid.direct(grid.jet(h[p[0]],m),m)
        else:
            f = zero.copy()
            for i in sorted(set(p)):
                rest = list(p)
                rest.remove(i)
                a,b = triad_optical._spatial(rest),triad_optical._spatial((i,))
                f += grid.advect(grid.jet(expected(rest),a),a,grid.jet(h[i],b),b)
        return grid.invert(f,m,triad.frequency(zs,p))
    lapse,bright,stress,trace = fourth.source(grid,key,motion,zs)
    ref = expected(key)
    factor = ref.copy()
    for i in sorted(set(key)):
        rest = list(key)
        rest.remove(i)
        factor += h[i]*expected(rest)
    np.testing.assert_allclose(bright,ref,atol=1.e-12,rtol=1.e-11)
    np.testing.assert_allclose(lapse,ref,atol=1.e-12,rtol=1.e-11)
    np.testing.assert_allclose(stress,pack(-.5*factor[...,None,None]*kin.outer(v,v)),
                               atol=1.e-12,rtol=1.e-11)
    assert trace<1.e-11
