"""Fourth-order mean charge transfer on a single closed slice."""
from functools import lru_cache
from itertools import combinations_with_replacement
from types import SimpleNamespace as NS

import numpy as np
from . import triad as tr
from .fourth_optical import _splits as splits
from .gap_metric import require

SUMS = tuple(combinations_with_replacement((1,2,3),2))
QUARTETS = tuple(tuple(sorted([-j for j in p]))+q
                 for i,p in enumerate(SUMS) for q in SUMS[i:])


@lru_cache(None)
def groupings(key):
    """Unordered multiset partitions, including the single block."""
    if not key:
        return ((),)
    sets = set()
    for row in groupings(key[1:]):
        sets.add(tuple(sorted(((key[0],),)+row)))
        for j,p in enumerate(row):
            sets.add(tuple(sorted(row[:j]+((key[0],)+p,)+row[j+1:])))
    return tuple(sorted(sets))


def hamiltonian(bg,fields,p):
    result = None
    for blocks in groupings(p):
        waves = [fields[q] for q in blocks]
        h = tr.spin.op(bg,waves)
        if result is None:
            result = {key:np.zeros_like(x,dtype=complex) for key,x in h.items()}
        for name,x in h.items():
            result[name] += x/tr.dm.weight(waves)
    return result


def numbers(bg,key,fields,ops,zs):
    """Compute the mean from the two equations of motion, then test it."""
    right,left = [np.zeros((3,2),complex) for _ in range(2)]
    outside = np.zeros_like(left)
    z = tr.frequency(zs,key)
    require(z.imag>0,"retarded conditions")
    for p,q in splits(key):
        if p not in ops:
            ops[p] = hamiltonian(bg,fields,p)
        h = ops[p]
        f,w = fields[p],fields[q]
        for j,ref in enumerate(bg.ket):
            i = len(q)-1
            right[i,j] += tr.dm.integrate(bg,h,tr.spin.bilinear(ref,w.ket[j]))
            left[i,j] += tr.dm.integrate(bg,h,tr.spin.bilinear(w.bra[j],ref))
            outside[i,j] += bg.w@np.sum(f.bra[j].rows.conj()*w.ket[j].rows,axis=(1,2))
    driven = (right-left)/z
    mean = driven.sum(axis=0)
    residual = mean+outside.sum(axis=0)
    size = (abs(outside)+abs(driven)).sum(axis=0)
    return NS(key=key,z=z,drive=driven,mean=mean,other=outside,
              defect=residual,scale=size,relative=abs(residual)/np.maximum(size,1.e-40))


def total(rows,zs,a,time,attr):
    """Add distinct conjugate partners for a physical real observable."""
    value = 0.
    for row in rows:
        p = row.key
        coeff = np.prod([a[j-1] if j>0 else a[-j-1].conjugate() for j in p])
        phase = np.exp(-1j*tr.frequency(zs,p)*time)
        mult = 1 if tr.reverse(p)==p else 2
        value += mult*(coeff*phase*getattr(row,attr)).real
    return value


def add_cubic(r,columns,sol):
    fields = {(j,):x for j,x in r.fields.items()}
    fields.update({key:case.field for key,case in sol.items()})
    test = tr.copy(r.first)
    trn = tr.dm.transitions(r.bg,tr.df.A,0.,0,r.response.p.mode)
    for j,p in enumerate(tr.TRIPLES):
        test.z = tr.frequency(r.zs,p)
        f = tr.df.synthesize(test,columns[f"wave_{j}"])
        tr.dm.attach(f,trn,columns[f"matter_{j}"])
        fields[p] = f
        other = tr.df.select(f,None,reverse=True)
        other.ket,other.bra = f.bra,f.ket
        fields[tr.reverse(p)] = other
    return fields
