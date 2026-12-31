"""Canonical optical stress for a single multi-index through fifth order.

All products use commuting coefficients, so each split of a multiset is taken
once. The unknown field at the output index is excluded here. Its linear
response belongs to the original optical pencil.
"""
from itertools import combinations
from math import factorial
from types import SimpleNamespace

import numpy as np

from . import timing_kinetic as kin, triad
from .gap_metric import require


def _splits(p):
    """All ordered, nonempty proper pairs with multiset sum p."""
    for i in range(1,len(p)):
        for a in sorted(set(combinations(p,i))):
            b = list(p)
            for j in a:
                b.remove(j)
            yield a, tuple(b)


def _powers(nodes,parts,motion,v,tile):
    """Y[p][m] is the coefficient at p of Q**m v. Omit zero columns."""
    y = {():{0:v}}
    for p in nodes:
        column = y[p] = {}
        if p!=nodes[-1]:
            column[1] = kin.mv(motion[p][1][tile],v)
        for a,b in parts[p]:
            q = motion[a][1][tile]
            for k,u in y[b].items():
                if k+1 in column:
                    column[k+1] = column[k+1]+kin.mv(q,u)
                else:
                    column[k+1] = kin.mv(q,u)
    return y


def _hamiltonian(nodes,parts,motion,v,tile,H):
    """L**2 = v exp(-Q) v. H = (1+h) L - beta. Store only H outside a tile."""
    Y = _powers(nodes,parts,motion,v,tile)
    length = {}
    for p in nodes:
        x = sum(((-1)**k/factorial(k))*kin.dot(v,col) for k,col in Y[p].items())
        length[p] = .5*(x-sum(length[a]*length[b] for a,b in parts[p]))
        H[p][tile] = length[p]+sum(motion[a][0][tile]*length[b] for a,b in parts[p])
        if p!=nodes[-1]:
            H[p][tile] += motion[p][0][tile]-motion[p][2][tile]


def _transport(grid,nodes,parts,H,zs,axes=None):
    """Transport each angular coefficient with its own past-decaying inverse."""
    top = nodes[-1]
    if axes is None:
        axes = ((1,0),)*len(zs)
    require(len(axes)==len(zs),"one spatial key per temporal label")
    space = {p:tuple(sum((1 if i>0 else -1)*axes[abs(i)-1][j] for i in p)
                     for j in (0,1)) for p in nodes}
    profiles,fields,I = {},{},{}
    # At degree five a cubic or quartic jet only pairs with degrees one and
    # two. Send each such term to its higher-degree target immediately and
    # retain derivatives only for singles and doubles. Both orders matter.
    pending = {top:np.zeros_like(H[top])}
    for p in nodes:
        z = triad.frequency(zs,p)
        require(z.imag>0,"past-decaying frequency")
        hp = grid.jet(H.pop(p),space[p])
        load = grid.direct(hp,space[p])
        for a,b in parts[p]:
            if max(len(a),len(b))>=3:
                continue
            load += grid.advect(profiles[a],space[a],fields[b],space[b])
        if p in pending:
            load += pending.pop(p)
        I[p] = grid.invert(load,space[p],z)
        if p==top:
            break
        ip = grid.jet(I[p],space[p])
        if len(p)>=3:
            for target in nodes:
                for a,b in parts[target]:
                    if a!=p:
                        continue
                    if target not in pending:
                        pending[target] = np.zeros_like(load)
                    pending[target] += grid.advect(ip,space[p],fields[b],space[b])
                    pending[target] += grid.advect(profiles[b],space[b],hp,space[p])
        else:
            profiles[p],fields[p] = ip,hp
    return I


def _stress(nodes,parts,motion,v,tile,I,i0):
    """Lapse I L, shear test 1/2 F d(v exp(-Q) v), F = (1+h) I / L."""
    top = nodes[-1]
    Y = _powers(nodes,parts,motion,v,tile)
    length,F,lapse = {},{():i0},{}
    for p in nodes:
        x = sum(((-1)**k/factorial(k))*kin.dot(v,col) for k,col in Y[p].items())
        l = length[p] = .5*(x-sum(length[a]*length[b] for a,b in parts[p]))
        lapse[p] = I[p][tile]+i0*l+sum(I[a][tile]*length[b] for a,b in parts[p])
        F[p] = I[p][tile]-i0*l+sum(motion[a][0][tile]*I[b][tile]-F[a]*length[b]
                                  for a,b in parts[p])
        if p!=top:
            F[p] += i0*motion[p][0][tile]

    # Insert the strain test in each possible slot of each matrix power.
    # The left and right strings contain k and j factors of Q respectively.
    shape = v.shape[:-1]
    matrix = np.zeros((*shape,3,3),complex)
    for p,q in [((),top),(top,()),*parts[top]]:
        left = {0:F[p][...,None]*v}
        if p:
            for a,b in [((),p),*parts[p]]:
                for k,u in Y[b].items():
                    if k in left:
                        left[k] = left[k]+F[a][...,None]*u
                    else:
                        left[k] = F[a][...,None]*u
        for k,u in left.items():
            right = sum(((-1)**(k+j+1)/factorial(k+j+1))*w for j,w in Y[q].items())
            matrix += .5*kin.outer(u,right)
    diagonal = np.diagonal(matrix,axis1=-2,axis2=-1)
    trace = -.5*(lapse[top]+sum(motion[a][0][tile]*lapse[b] for a,b in parts[top]))
    error = np.max(abs(diagonal.sum(axis=-1)-trace))
    cross = np.stack([matrix[...,i,j]+matrix[...,j,i] for i,j in ((0,1),(0,2),(1,2))],axis=-1)
    return lapse[top],np.concatenate((diagonal,cross),axis=-1),error


def source(grid,key,motion,zs,*,lower=None,axes=None):
    """Return direct lapse, brightness, six strain rows and maximum trace error.

    motion[p] = (h,Q,beta) for each nonempty proper signed submultiset p.
    Singletons use tuple keys too. Supply a dictionary as lower to retain all
    lower-order brightness coefficients, including their induced responses.
    axes gives the two integer wave numbers of each positive temporal label.
    """
    key = tuple(sorted(key))
    require(2<=len(key)<=5 and all(1<=abs(j)<=len(zs) for j in key),
            "signed optical product of degree two to five")
    nodes = [a for a,b in _splits(key)]+[key]
    parts = {p:tuple(_splits(p)) for p in nodes}
    shape = (grid.steps,*grid.x.shape)
    v = np.stack([grid.orbit(t)[2] for t in grid.times])
    tiles = [slice(i,i+4) for i in range(0,grid.steps,4)]
    H = {p:np.empty(shape,complex) for p in nodes}
    for tile in tiles:
        _hamiltonian(nodes,parts,motion,v[tile],tile,H)
    I = _transport(grid,nodes,parts,H,zs,axes)
    lapse = np.empty(shape,complex)
    stress = np.empty((*shape,6),complex)
    trace = 0.
    for tile in tiles:
        lapse[tile],stress[tile],err = _stress(nodes,parts,motion,v[tile],tile,I,grid.i0)
        trace = max(trace,err)
    if lower is not None:
        lower.update({p:I[p] for p in nodes[:-1]})
    return lapse,I[key],stress,trace


def primary_load(grid,raw):
    """Project a spatial (1,0) source onto the original scaled field pencil.

    Pass the output of source. The off-diagonals are symmetric sums, so
    halve each of them when recovering the full symmetric tensor. The
    composite-frequency force uses column one of timing_kinetic.project.
    """
    lapse,brightness,packed,_ = raw
    stress = np.empty((*brightness.shape,3,3),dtype=packed.dtype)
    for i in range(3):
        stress[...,i,i] = packed[...,i]
    for k,(i,j) in enumerate(((0,1),(0,2),(1,2)),start=3):
        stress[...,i,j] = stress[...,j,i] = .5*packed[...,k]
    result = SimpleNamespace(first=brightness,brightness=brightness,terms={},
                             lapse=lapse,stress=stress)
    return kin.project(grid,[result])[0][:,1]
