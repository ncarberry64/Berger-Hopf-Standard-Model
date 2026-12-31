"""How much of the known third order does finite resonant transport contain?"""
from functools import lru_cache

import numpy as np
from scipy import linalg as la

from . import finite_induction as fi, triad, timing_series, triad_stability as st


def coefficients(r, s, forces=None):
    """Retarded Taylor coefficients at the origin, without finite launch transients."""
    d = r.response.d
    v = s.vertex(r.columns[:,r.jx])
    left = la.pinv(r.columns[:,:d.n].T)
    shear = la.pinv((r.columns[:,d.q]*d.scale[d.q]).T)
    rows = []

    def grad(u, m, k):
        mat = s.diff[((m+k)//2)%2, ((m-k)//2)%2]
        b = u.reshape(s.n,s.n)
        return (mat@b).ravel(),(b@mat.T).ravel()

    def indices(key):
        return sum(int(np.sign(j)) for j in key),int(triad.frequency(r.k,key))

    @lru_cache(None)
    def product(key):
        m, k = indices(key)
        freq = triad.frequency(r.zs,key)
        if len(key)==1:
            i = abs(key[0])-1
            return s.D[i]*(v[i] if m>0 else -v[i].conj())/(freq-k)
        result = np.zeros_like(v[0])
        for j in sorted(set(key)):
            other = list(key)
            other.remove(j)
            b = product(tuple(other))
            p,q = indices(other)
            mp,kp = m-p,k-q
            u = v[abs(j)-1]
            if j<0:
                u = u.conj()
            up,uq = grad(u,mp,kp)
            bp,bq = grad(b,p,q)
            result += ((q+4*kp)*u+(p-q*s.p)*up+(p-q*s.q)*uq)*b
            result += u*((kp*s.p-mp)*bp+(kp*s.q-mp)*bq)
        return result/(freq-k)

    for key in triad.TRIPLES:
        m,k = indices(key)
        indices_out = np.flatnonzero(r.k==k)
        if not len(indices_out):
            continue
        i = indices_out[0]
        z = triad.frequency(r.zs,key)
        force = np.zeros(len(d.g),complex)
        force[r.jx] = s.VT[i]@(s.w*product(key))
        if forces is not None:
            forces[key] = force.copy()
        x = timing_series.forced(d,z,force[:,None])[:,0]
        delta = -1j*(z-r.zs)
        rates = dict(charged=timing_series.pair(delta*(left@x[:d.n])),
                     shear=timing_series.pair(delta*(shear@(x[d.q]*d.scale[d.q]))))
        rows.append(dict(triple=key,rates=rates))
    return rows


def compare(raw, n):
    r = fi.fields(raw,n)
    archive = raw[f"triad_{n}"]["results"]["cubic"]
    a = np.array(raw["triad_analysis"]["results"][-1]["modes"]["charged"]["refined"]["initial"])
    out = {}
    for label,rows in (("archive",archive),("resonant",coefficients(r,fi.Brightness(r,2*n+10,4)))):
        out[label] = {}
        for name in ("charged","shear"):
            c, h = triad.extract(rows,name)
            correction = st.rhs(a, np.zeros(3),c,h)/a
            out[label][name] = dict(real=c.real,imag=c.imag,mixing=timing_series.pair(h),
                                     relative_rate=correction.real,linear=r.zs.imag)
    return dict(n=n,results=out)
