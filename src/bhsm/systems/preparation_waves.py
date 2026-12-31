"""Isotropic optical transport in the diagonal and shear sectors of one passing sky."""
import numpy as np

from .directional_vertices import frames, symbols
from .gap_metric import require


class Waves:
    """Two odd-under-u shear rows mix at contact. The two diagonal rows transmit."""
    def __init__(self, pair, order=12):
        labels, norms, _ = frames(pair.r.a, 2)
        self.freq2 = np.array([4*(j+1)*(j+2)+.8 for j, _ in labels])
        self.scale = np.sqrt(6)/pair.loop.scale
        x, w = np.polynomial.legendre.leggauss(order)
        r = (1+x[:, None, None])/2
        s2 = (1+x[None, :, None])/2
        az = np.pi*(np.arange(2*order)+.5)/order
        u = r*np.sqrt(s2)
        v = np.sqrt((1-r*r)*(1-s2))*np.cos(az)
        vr = np.sqrt(1-s2)*np.sin(az)
        phase = np.arctan2(-2*r*np.sqrt(1-r*r)*vr, 2*r*r-1-u*u+v*v)/2
        samples = np.array([symbols(u+v, u-v, phase+t, labels, norms, rotations=0)[..., 1:]
                             for t in np.arange(5)*np.pi/5])
        coeff = np.sqrt(6)*np.fft.rfft(samples, axis=0)/5
        self.n = n = 12
        self.k = np.zeros((n, 4))
        self.rot = np.zeros((n, n))
        self.split = np.zeros(n)
        rows = []
        for index, (j, cross) in enumerate(labels):
            self.split[len(rows):len(rows)+2*j+1] = cross
            self.k[len(rows), index] = 1.
            rows.append(coeff[0, ..., index].real)
            for h in range(1, j+1):
                b = len(rows)
                self.k[b, index] = 1.
                self.rot[b+1, b], self.rot[b, b+1] = 2*h, -2*h
                rows.extend([2*coeff[h, ..., index].real, -2*coeff[h, ..., index].imag])
        table = np.reshape(rows, (n, -1))
        weights = np.broadcast_to(np.outer(w, w)[:, :, None]/(8*order), v.shape).ravel()
        self.q = (table*weights)@table.T
        self.q *= self.split[:, None] == self.split
        self.bulk = np.zeros_like(self.q)
        for t in np.arange(5)*np.pi/5:
            p = self.rotation(t)
            self.bulk += p.T@self.q@p/5
        require(np.max(abs(self.k.T@self.bulk@self.k-.8*np.eye(4))) < 1.e-10,
                "isotropic strain work")
        self.gk = self.bulk@self.k
        self.rk = self.rot@self.k

    def rotation(self, t):
        f = abs(self.rot).sum(axis=0)
        return np.diag(np.cos(f*t))+self.rot*(np.sinc(f*t/np.pi)*t)
