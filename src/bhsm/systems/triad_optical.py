"""Tagged temporal modes of the same spatial harmonic, through cubic optical stress."""
from itertools import permutations
from types import SimpleNamespace as NS

import numpy as np

from . import timing_kinetic as kin
from .gap_metric import require


def _spatial(labels):
    return sum(1 if i > 0 else -1 for i in labels), 0


def _orders(labels):
    """Ordered products of commuting coefficients. Repeated labels count only once."""
    return sorted(set(permutations(labels)))


def _first_fields(grid, ws):
    """Evaluate the angular basis just once per orbital step for all three columns."""
    d = grid.response.d
    x = d.scale[:, None]*np.asarray(ws).T
    h, q, beta, vel = [], [], [], []
    for t in grid.times:
        z, _, v = grid.orbit(t)
        lapse, tensor, shift = kin.basis(grid.response, z)
        h.append((lapse@x[d.r:d.r+d.m]).T.reshape(len(ws), *z.shape))
        q.append(np.einsum("nkij,km->mnij", tensor, x[d.q]).reshape(len(ws), *z.shape, 3, 3))
        dot = np.einsum("nki,ni->nk", shift, v.reshape(-1, 3))
        beta.append((dot@x[d.r+d.m:]).T.reshape(len(ws), *z.shape))
        vel.append(v)
    return np.stack(vel), np.stack(h, axis=1), np.stack(q, axis=1), np.stack(beta, axis=1)


class Flow:
    """Label i uses ws[i-1] and zs[i-1]. Label -i is its physical conjugate."""

    def __init__(self, grid, ws, zs):
        require(len(ws) == len(zs) > 0, "matching optical columns and frequencies")
        require(all(z.imag > 0 for z in zs), "retarded growth in the past")
        self.grid = grid
        self.first, self.direct, self.completed = {}, {}, {}
        self.v, lapse, strain, shift = _first_fields(grid, ws)
        for i, (z, h, q, beta) in enumerate(zip(zs, lapse, strain, shift, strict=True), 1):
            for j in (i, -i):
                if j < 0:
                    z, h, q, beta = -z.conjugate(), h.conj(), q.conj(), beta.conj()
                key = _spatial((j,))
                u = kin.mv(q, self.v)
                l = -.5*kin.dot(self.v, u)
                g = grid.jet(l+h-beta, key)
                b = grid.invert(grid.direct(g, key), key, z)
                self.first[j] = NS(key=key, z=z, h=h, q=q, u=u, l=l, g=g, b=b,
                                   jet=grid.jet(b, key), f=b+grid.i0*(h-l))

    def _quadratic(self, pair):
        if pair in self.direct:
            return self.direct[pair]
        require(len(pair) == 2, "temporal pair")
        grid = self.grid
        key = _spatial(pair)
        z = sum(self.first[i].z for i in pair)
        ij = [(self.first[i], self.first[j]) for i, j in _orders(pair)]
        l = sum(.25*kin.dot(i.u, j.u)-.5*i.l*j.l for i, j in ij)
        hamiltonian = l+sum(i.h*j.l for i, j in ij)
        source = grid.direct(grid.jet(hamiltonian, key), key)
        for i, j in ij:
            source += grid.advect(i.jet, i.key, j.g, j.key)
        b = grid.invert(source, key, z)
        f = b-grid.i0*l+sum(i.b*j.h-i.f*j.l for i, j in ij)
        self.direct[pair] = NS(key=key, z=z, b=b, f=f, l=l, hamiltonian=hamiltonian)
        return self.direct[pair]

    def second(self, pair):
        """Return the direct quadratic lapse, brightness, six strain rows and trace error."""
        pair = tuple(sorted(pair))
        v, i0 = self.v, self.grid.i0
        d = self._quadratic(pair)
        ij = [(self.first[i], self.first[j]) for i, j in _orders(pair)]
        lapse = d.b+i0*d.l+sum(i.b*j.l for i, j in ij)
        trace = -.5*(lapse+sum(i.h*(j.b+i0*j.l) for i, j in ij))
        mixed = sum(i.f[..., None]*j.u-i0[..., None]*kin.mv(i.q, j.u)/3 for i, j in ij)

        def stress(r, s):
            value = -d.f*v[..., r]*v[..., s]
            value += .5*(v[..., r]*mixed[..., s]+v[..., s]*mixed[..., r])
            value -= i0*sum(i.u[..., r]*j.u[..., s] for i, j in ij)/6
            return .5*value
        diagonal = [stress(i, i) for i in range(3)]
        tests = np.stack(diagonal+[2*stress(i, j) for i, j in ((0, 1), (0, 2), (1, 2))], axis=-1)
        return lapse, d.b, tests, np.max(abs(sum(diagonal)-trace))

    def _complete(self, pair, sol):
        """Add the linear action of the driven metric to the direct quadratic terms."""
        if pair in self.completed and self.completed[pair].solution is sol:
            return self.completed[pair]
        grid = self.grid
        d = self._quadratic(pair)
        require(sol.key == d.key and abs(sol.z-d.z) < 1.e-10, "same driven geometry")
        h, q, beta = sol.motion
        u = kin.mv(q, self.v)
        l = -.5*kin.dot(self.v, u)
        metric = h+l-beta
        induced = grid.invert(grid.direct(grid.jet(metric, d.key), d.key), d.key, d.z)
        b = d.b+induced
        f = d.f+induced+grid.i0*(h-l)
        result = NS(key=d.key, z=d.z, h=h, q=q, u=u, l=d.l+l, f=f, b=b, solution=sol,
                    g=grid.jet(d.hamiltonian+metric, d.key), jet=grid.jet(b, d.key))
        self.completed[pair] = result
        return result

    def cubic(self, triple, solutions, target=None):
        """All direct and induced optical terms in one first-harmonic return."""
        triple = tuple(sorted(triple))
        key = _spatial(triple)
        require(len(triple) == 3 and key == kin.A, "a cubic return to (1,0)")
        grid, v = self.grid, self.v
        i0 = grid.i0
        z = sum(self.first[i].z for i in triple) if target is None else target
        terms = [(self.first[i], self.first[j], self.first[k]) for i, j, k in _orders(triple)]
        pairs = []
        for i in sorted(set(triple)):
            rest = list(triple)
            rest.remove(i)
            pair = tuple(rest)
            pairs.append((self.first[i], self._complete(pair, solutions[pair])))
        l = sum(.5*kin.dot(i.u, j.u)-i.l*j.l for i, j in pairs)
        l -= sum(kin.dot(i.u, kin.mv(j.q, k.u)) for i, j, k in terms)/12
        hamiltonian = l+sum(i.h*j.l+j.h*i.l for i, j in pairs)
        source = grid.direct(grid.jet(hamiltonian, key), key)
        for i, j in pairs:
            source += grid.advect(i.jet, i.key, j.g, j.key)+grid.advect(j.jet, j.key, i.g, i.key)
        b = grid.invert(source, key, z)
        f = b-i0*l+sum(i.b*j.h+j.b*i.h-i.f*j.l-j.f*i.l for i, j in pairs)
        lapse = b+i0*l+sum(i.b*j.l+j.b*i.l for i, j in pairs)
        # Variation of exp(-Q), contracted only against symmetric test tensors.
        stress = -kin.outer(v, v)*f[..., None, None]
        vector = np.zeros_like(pairs[0][0].u)
        for i, j in pairs:
            vector += i.u*j.f[..., None]+j.u*i.f[..., None]
            vector -= (i0/3)[..., None]*(kin.mv(i.q, j.u)+kin.mv(j.q, i.u))
            stress -= (i0/3)[..., None, None]*kin.outer(i.u, j.u)
        for i, j, k in terms:
            jk = kin.mv(j.q, k.u)
            vector += (i0/12)[..., None]*kin.mv(i.q, jk)-(i.f/3)[..., None]*jk
            stress -= (i.f/6)[..., None, None]*kin.outer(j.u, k.u)
            stress += (i0/12)[..., None, None]*kin.outer(i.u, jk)
        stress += kin.outer(v, vector)
        return NS(first=self.first[triple[-1]].b, brightness=b, lapse=lapse, stress=.5*stress,
                  terms={}, velocity=v, frequency=z, source=source)

    def retarget(self, result, target):
        """Change only the last brightness inverse for projection onto an output pole."""
        b = self.grid.invert(result.source, kin.A, target)
        delta = b-result.brightness
        stress = result.stress-.5*delta[..., None, None]*kin.outer(self.v, self.v)
        return NS(first=result.first, brightness=b, lapse=result.lapse+delta, stress=stress,
                  terms={}, velocity=self.v, frequency=target, source=result.source)
