"""Batched stress and charged response of the four lowest even tensor shapes."""
import numpy as np

from .directional_vertices import Strain, frames
from .gap_metric import require


class Stresses:
    """Evaluate all pressure moments and the reciprocal force at one time."""

    def __init__(self, pair, *, subtract_reference=True):
        self.r = r = pair.r
        self.labels, _, fields = frames(r.a, 2)
        rows = [Strain(r, field) for field in fields]
        # The two spin blocks have opposite signs in t and mag, equal signs in v.
        n = self.n = r.a.m
        i, j = self.ij = np.tril_indices(n)
        index = self.index = np.empty((n, n), dtype=int)
        index[i, j] = index[j, i] = np.arange(len(i))
        self.factor = np.where(i == j, 1., 2.)

        def pack(h, sign):
            block = h[:, :n, :n]
            require(np.max(abs(block-sign*h[:, n:, n:])) < 1.e-11
                    and np.max(abs(block-block.transpose(0, 2, 1))) < 1.e-11
                    and np.max(abs(h[:, :n, n:])) < 1.e-11
                    and np.max(abs(h[:, n:, :n])) < 1.e-11, "spin block symmetry")
            return np.ascontiguousarray(block[:, i, j])

        self.t = pack(np.array([s.t for s in rows]), -1)
        self.mag = pack(np.concatenate([s.mag for s in rows]), -1)
        self.v = pack(r.v, 1)
        self.g = np.array([s.G for s in rows])
        self.b = np.array([s.B for s in rows])
        self.w = np.array([s.W for s in rows])
        self.reference = np.zeros(len(rows))
        if subtract_reference:
            target = pair.solve()[0]
            self.reference = np.array([s.jet(target)[0] for s in rows])

    def evaluate(self, state, d):
        """Return the load relative to the chosen background and the Hamiltonian vector of d·P(X) at fixed d."""
        d = np.asarray(d)
        _, _, p, speed = self.r.unpack(state)
        # Compress real and imaginary dyads to one symmetric block per mass component.
        c = state[:4*self.n].reshape(2, 2, self.n).transpose(1, 0, 2)
        dyad = c.transpose(0, 2, 1)@c
        i, j = self.ij
        a, b = dyad[:, i, j]*self.factor
        odd = a-b
        rho = 2*(self.v@(a+b))
        current = (self.mag@odd).reshape(4, -1)
        field = self.g@rho
        wp, bp = self.w@speed, self.b@p
        lam = self.r.a.lam
        moment = (2*(self.t@odd+current@p)+.5*(field@rho)
                  +(wp@speed+bp@p)/lam-self.reference)
        mag = d@self.t+(d[:, None]*p).ravel()@self.mag
        scalar = (d@field)@self.v
        first = (scalar+mag)[self.index]@c[0].T
        second = (scalar-mag)[self.index]@c[1].T
        flow = np.concatenate((first[:, 1], second[:, 1], -first[:, 0], -second[:, 0],
                               d@wp, -d@(bp+lam*current)))
        return moment, flow
