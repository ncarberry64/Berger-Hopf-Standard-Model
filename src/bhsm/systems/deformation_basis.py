"""Smooth scalar, solenoidal vector and transverse traceless tensor harmonics on S^3."""
from math import comb, sqrt

import numpy as np
from scipy.special import eval_jacobi, gammaln

from .gap_metric import require


def _couple(m, n, rank, limit):
    """Maximal spin products, ordered by absolute curl and then handedness."""
    records = []
    for sign in (1, -1):
        low = max(abs(m-sign*n), abs(m+sign*n)-2*rank)
        for d in range(low, limit-rank+1, 2):
            records.append((d, sign))
    records.sort(key=lambda entry: entry[0])
    curls = np.array([sign*(d+rank+1) for d, sign in records], dtype=int)
    terms = []
    for sign in (1, -1):
        a = sign*n
        for p in range(-rank, rank+1):
            i, j = abs(m-p), abs(a-p)
            phase = (-1)**((abs(a)+abs(p)-j)//2)
            indices, weights = [], []
            for l, (d, h) in enumerate(records):
                if h != sign or d < i+j:
                    continue
                numerator = comb(d, (d+m+a)//2-p)*comb(2*rank, rank+p)
                denominator = comb(d+2*rank, (d+m+a)//2+rank)
                indices.append(l)
                weights.append(phase*sqrt(numerator/denominator))
            if indices:
                terms.append((sign, p, (i, j), np.asarray(indices), np.asarray(weights)))
    return curls, terms


def _frames(x, z, sign, differentiate):
    """Killing frame and its spin-two products with radial factors of i removed."""
    unit, zero = np.ones_like(x), np.zeros_like(x)
    # Vectors are stored with the orthonormal frame index last.
    ep = np.stack((unit, -z, sign*x), axis=1)/sqrt(2.)
    em = np.stack((-unit, -z, sign*x), axis=1)/sqrt(2.)
    ez = np.stack((zero, x, sign*z), axis=1)
    v = [em, ez, ep]

    def symmetric(a, b):
        return a[:, :, None]*b[:, None, :]+b[:, :, None]*a[:, None, :]

    def products(a, b):
        return [symmetric(a[0], b[0])/2, symmetric(a[0], b[1])/sqrt(2.),
                (symmetric(a[1], b[1])-symmetric(a[0], b[2]))/sqrt(6.),
                symmetric(a[2], b[1])/sqrt(2.), symmetric(a[2], b[2])/2]

    t = products(v, v)
    if not differentiate:
        return {1: (v, None), 2: (t, None)}
    dv = [ez/sqrt(2.), np.stack((zero, z, -sign*x), axis=1), ez/sqrt(2.)]
    dt = [a+b for a, b in zip(products(v, dv), products(dv, v), strict=True)]
    dr = (2*x*z)[:, None]
    return {1: (v, [a/dr for a in dv]), 2: (t, [a/dr[:, :, None] for a in dt])}


def _scalar(y, i, j, count, differentiate):
    """Same Jacobi convention as selection_modes.radial, including finite axis values."""
    k = np.arange(count)
    lognorm = (np.log(2*k+i+j+1)+gammaln(k+1)+gammaln(k+i+j+1)
               -gammaln(k+i+1)-gammaln(k+j+1))
    factor = (y**(i/2)*(1-y)**(j/2))[:, None]*np.exp(.5*lognorm)
    b = factor*eval_jacobi(k, j, i, 2*y[:, None]-1)
    if not differentiate:
        return b, None
    d = factor*eval_jacobi(np.maximum(k-1, 0), j+1, i+1, 2*y[:, None]-1)*(k+i+j+1)
    d[:, 0] = 0.
    d += (i/(2*y)-j/(2*(1-y)))[:, None]*b
    return b, d


class Basis:
    """One Fourier sector in the increasing-y, phi, psi frame. Remove the common phase."""

    def __init__(self, key, count):
        m, n = key
        require(count >= 1 and all(int(v) == v for v in (m, n, count)), "integral angular orders")
        self.key, self.count = (m, n), count
        degrees = abs(m)+abs(n)+2*np.arange(count)
        self.L = degrees*(degrees+2)
        self.omega, self._vectors = _couple(m, n, 1, degrees[-1]+1)
        self.tensor_curl, self._tensors = _couple(m, n, 2, degrees[-1])
        self.kappa = self.tensor_curl**2-1
        self._powers = {(abs(m), abs(n)): count}
        for _, _, key, col, _ in self._vectors+self._tensors:
            self._powers[key] = max(self._powers.get(key, 0), len(col))

    def _batch(self, y, differentiate):
        x, z = np.sqrt(y), np.sqrt(1-y)
        tables = {k: _scalar(y, *k, n, differentiate) for k, n in self._powers.items()}
        f = tables[tuple(map(abs, self.key))][int(differentiate)][:, :self.count]
        b = np.zeros((len(y), len(self.omega), 3))
        t = np.zeros((len(y), len(self.kappa), 3, 3))
        for direction in (1, -1):
            frames = _frames(x, z, direction, differentiate)
            for rank, out, terms in ((1, b, self._vectors), (2, t, self._tensors)):
                e, de = frames[rank]
                for sign, p, key, columns, weight in terms:
                    if sign != direction:
                        continue
                    radial, grad = tables[key]
                    shape = (len(y), len(columns))+(1,)*rank
                    a = (radial[:, :len(columns)]*weight).reshape(shape)
                    if differentiate:
                        da = (grad[:, :len(columns)]*weight).reshape(shape)
                        out[:, columns] += da*e[p+rank][:, None]+a*de[p+rank][:, None]
                    else:
                        out[:, columns] += a*e[p+rank][:, None]
        phase = np.array([1j, 1., 1.])
        return f, b*phase, t*(phase[:, None]*phase)

    def _values(self, y, differentiate):
        y = np.atleast_1d(np.asarray(y, float))
        require(y.ndim == 1 and np.all((y >= 0) & (y <= 1)), "latitudes in [0,1]")
        if differentiate:
            require(np.all((y > 0) & (y < 1)), "component derivatives use interior latitudes")
        batch = 4096
        if len(y) <= batch:
            return self._batch(y, differentiate)
        result = (np.empty((len(y), self.count)), np.empty((len(y), len(self.omega), 3), complex),
                  np.empty((len(y), len(self.kappa), 3, 3), complex))
        for start in range(0, len(y), batch):
            ids = slice(start, start+batch)
            for grid, values in zip(result, self._batch(y[ids], differentiate), strict=True):
                grid[ids] = values
        return result

    def evaluate(self, y):
        """Return scalar, vector and tensor components with harmonic index second."""
        return self._values(y, False)

    def derivative(self, y):
        """Return component derivatives with respect to y, excluding connection terms."""
        return self._values(y, True)


def basis(key, count):
    """Build both curl signs at the specified phases and scalar radial count."""
    return Basis(key, count)
