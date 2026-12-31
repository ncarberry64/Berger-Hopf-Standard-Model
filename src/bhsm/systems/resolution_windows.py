"""Proper-time means on the same retarded branch, all measured from one origin."""
from fractions import Fraction as F

import numpy as np

from . import sixth_contrast as sc, sixth_direction as sd, sixth_proper as sp, triad
from .gap_metric import require


PERIOD = 2*np.pi


def means(parts, zs, lapse, count, degree=6):
    """Difference adjacent proper-time primitives before projecting onto products.

    Primitive j uses the lapse integral and moving endpoint from age zero
    through j*T. No phase or proper-time origin is reset between intervals.
    """
    require(count >= 2, "at least two intervals")
    require(degree in (4,6) and max(map(len,parts)) == degree, "matching field degree")
    matrices = {k:np.empty((count,len(labels),len(labels)),complex)
                for k,labels in sc.BASES.items() if 2*k <= degree}
    before = dict.fromkeys(parts, 0j)
    for j in range(count):
        end = sp.primitive(parts,zs,lapse,(j+1)*PERIOD)
        for k in matrices:
            labels = sc.BASES[k]
            M = matrices[k][j]
            for i,p in enumerate(labels):
                for r in range(i,len(labels)):
                    key = triad.reverse(p)+labels[r]
                    value = (end[key]-before[key])/PERIOD
                    M[i,r] = value.real if i == r else value
                    M[r,i] = M[i,r].conjugate()
        before = end
    return matrices


def sequence(matrices, launch, ratio, cap, degree=6):
    """Certify each consecutive comparison with exact coefficients.

    The test acts directly on the stored means. In particular, 1+ratio
    and the subtraction are rational, so no floating-point difference is
    being treated as exact. A positive first mean and a positive excess
    at each step imply positivity of every mean by induction.
    """
    if degree not in (4,6) or set(matrices) != set(range(1,degree//2+1)):
        raise ValueError("matching matrices of degree four or six")
    count = len(matrices[1])
    if (count < 2 or ratio < 0 or
            any(len(v) != count for v in matrices.values())):
        raise ValueError("expected a sequence of matching forms and nonnegative ratio")
    def check(terms):
        forms = [sd.lower_form(terms(matrices[k]),k,launch) if k in matrices
                 else {(6,0,0):F(0)} for k in sc.BASES]
        return [sd.cover(forms,face,cap) for face in range(3)]
    first = check(lambda x:[(1,x[0])])
    def pair(j):
        return check(lambda x:[(1,x[j+1]),(-1-F(ratio),x[j])])
    return dict(first=first,**summarize(count,pair))


def summarize(count, pair):
    """Keep each face's smallest exact lower bound across consecutive pairs."""
    worst = [None]*3
    leaves = [0]*3
    for j in range(count-1):
        faces = pair(j)
        for i,row in enumerate(faces):
            leaves[i] += row["leaves"]
            value = F(int(row["numerator"]),int(row["denominator"]))
            if worst[i] is None or value < worst[i][0]:
                worst[i] = (value,dict(first_interval=j+1,**row))
    return dict(intervals=count,pairs=count-1,excess_leaves=leaves,
                smallest_excess=[row for _,row in worst])


def feedback(changes, launch, limit, cap, uncertainty=F(0)):
    """Certify |D4|+|D6| < limit D2 for changes Dk in squared contrast.

    Each change is (later, earlier), or (stored change, zero). Order
    the diagonal entries of the higher-degree terms to give -|later-earlier|
    under exact subtraction. The off-diagonal bound in lower_form is already
    an adverse absolute value, before any terms sharing powers are combined.
    """
    require(limit > 0, "positive nonlinear allowance")
    forms = []
    for k in sc.BASES:
        after,before = changes[k]
        weight = F(limit) if k==1 else F(1)
        if k > 1:
            require(all(np.all(x.diagonal().imag==0) for x in (after,before)), "real diagonal")
            after,before = after.copy(),before.copy()
            a,b = after.diagonal().real.copy(),before.diagonal().real.copy()
            np.fill_diagonal(after,np.minimum(a,b))
            np.fill_diagonal(before,np.maximum(a,b))
        forms.append(sd.lower_form([(weight,after),(-weight,before)],k,launch,uncertainty))
    return [sd.cover(forms,face,cap) for face in range(3)]


def timing(zs, launch, lapse, start, cap):
    """First possible optical exit from the weak box, on this history only."""
    growth = np.asarray(zs).imag
    require(0 < start < cap and np.all(growth > 0), "growing retarded modes")
    limit = np.log(float(cap/start))/growth.max()
    a = np.asarray(launch)*float(cap)
    variation = sum(abs(v)*np.prod([a[abs(j)-1] for j in key])
                    for key,v in lapse.items() if key)
    base = float(lapse[()].real)
    require(base > variation and lapse[()].imag == 0, "forward retained mean lapse")
    return dict(first_possible_optical_exit=limit,mode=int(np.argmax(growth)+1),
                baseline_lapse=base,lapse_triangle=variation,
                estimated_intervals=(base-variation)*limit/PERIOD,
                phase_shift_at_exit=-limit*(2*zs[2]-zs[0]-zs[1]).real)


def evaluate(matrices, amplitudes):
    """Contributions by degree at the specified launch."""
    terms = []
    for k in sorted(matrices):
        x = sc.products(amplitudes,k)
        terms.append(np.einsum("i,tij,j->t",x.conj(),matrices[k],x).real)
    return np.column_stack(terms)
