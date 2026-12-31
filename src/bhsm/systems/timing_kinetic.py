"""Cubic collisionless response of the two first harmonics on the smooth parent.

Use canonical great-circle actions and the original null Hamiltonian.  Mean and
mixed brightness are transported even where the metric projection has no row.
"""
from itertools import product
from types import SimpleNamespace

import numpy as np
from scipy.special import roots_legendre

from . import coupled_geometry, coupled_shift, selection_modes
from .gap_metric import require
from .selection_rays import intensity


A, B, O = (1, 0), (0, 1), (0, 0)


def add(i, j):
    return i[0]+j[0], i[1]+j[1]


def neg(i):
    return -i[0], -i[1]


def dot(a, b):
    return np.einsum("...i,...i->...", a, b)


def mv(a, b):
    return np.einsum("...ij,...j->...i", a, b)


def outer(a, b):
    return a[..., :, None]*b[..., None, :]


def contract(a, b):
    return np.einsum("...ij,...ij->...", a, b)


def conjugates(items):
    return {**items, **{neg(key): v.conj() for key, v in items.items() if key != O}}


def legendre_derivatives(nodes, weights):
    """Factor out endpoint square roots before differentiating trigonometric modes."""
    count = len(nodes)
    b = (-1.)**np.arange(count)*np.sqrt((1-nodes**2)*weights)
    diff = nodes[:, None]-nodes
    deriv = (b[None, :]/b[:, None])/(diff+np.eye(count))
    deriv -= np.diag(deriv.sum(axis=1))
    result = {}
    for left, right in product((0, 1), repeat=2):
        root = np.sqrt((1+nodes)**left*(1-nodes)**right)
        result[left, right] = (root[:, None]*deriv/root[None, :]
                               +np.diag(.5*left/(1+nodes)-.5*right/(1-nodes)))
    return result


class Orbits:
    """Uniform plane ratios p=X+Y, q=X-Y and a half-period midpoint grid."""
    def __init__(self, response, order, steps):
        require(steps % 2 == 0, "paired harmonics")
        self.response = response
        self.steps = steps
        u, w = roots_legendre(order)
        self.diff = legendre_derivatives(u, w)
        self.p, self.q = p, q = np.meshgrid(u, u, indexing="ij")
        self.weights = np.outer(w, w)/4
        self.x, self.y = (p+q)/2, (p-q)/2
        self.a, self.b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
        self.c, self.d = np.sqrt((1+p)*(1-q))/2, np.sqrt((1-p)*(1+q))/2
        self.times = (np.arange(steps)+.5)*np.pi/steps
        self.k = np.rint(2*np.fft.fftfreq(steps, 1./steps)).astype(int)[:, None, None]
        self.i0, self.dx, self.dy = intensity(response.state[3], 1.5/response.p.gamma,
                                             self.x, self.y)

    def orbit(self, time):
        e = np.exp(1j*time)
        z = self.a*e+self.b/e
        w = self.c*e-self.d/e
        dz = 1j*(self.a*e-self.b/e)
        x, y = abs(z), abs(w)
        v = np.stack(((z.conj()*dz).real/(x*y), self.x/x, self.y/y), axis=-1)
        return z, w, v

    def fourier(self, f, key):
        odd = sum(key) % 2
        carrier = np.exp(1j*odd*self.times[:, None, None])
        return np.fft.fft(f/carrier, axis=0), self.k+odd, carrier

    def invert(self, f, key, frequency):
        """Retarded solution for sources growing from zero in the remote past."""
        c, k, e = self.fourier(f, key)
        return e*np.fft.ifft(c/(frequency-k), axis=0)

    def jet(self, f, key):
        """Return the value, -i d/dtau, and derivatives at fixed canonical angles."""
        c, k, e = self.fourier(f, key)
        dp, dq = np.empty_like(c), np.empty_like(c)
        m, n = key
        # On each stride k increases by a multiple of four. The power parities agree.
        for start in (0, 1):
            l = int(k[start, 0, 0])
            def matrix(j):
                return self.diff[((l+j)//2) % 2, ((l-j)//2) % 2]
            dp[start::2] = matrix(m+n)@c[start::2]
            dq[start::2] = c[start::2]@matrix(m-n).T
        return (f, *(e*np.fft.ifft(v, axis=0) for v in (k*c, dp, dq)))

    def advect(self, f, p, g, q):
        """Bilinear brightness term for an occupied mode p and Hamiltonian mode q."""
        b, kb, bp, bq = f
        h, kh, hp, hq = g
        return (kb*h + 4*b*kh
                + ((p[0]+p[1])*b-self.p*kb)*hp + ((p[0]-p[1])*b-self.q*kb)*hq
                - ((q[0]+q[1])*h-self.p*kh)*bp - ((q[0]-q[1])*h-self.q*kh)*bq)

    def direct(self, g, q):
        h, kh, _, _ = g
        return ((4*self.i0+self.x*self.dx+self.y*self.dy)*kh
                -(q[0]*self.dx+q[1]*self.dy)*h)

    def average(self, f):
        return np.sum(self.weights*np.mean(f, axis=0))


def basis(response, z):
    """Columns for the physical lapse, tensor and vector fields on one axis."""
    d = response.d
    lat, phase = (abs(z)**2).ravel(), (z/abs(z)).ravel()
    f = selection_modes.radial(lat, 1, 0, d.m)[0]*phase[:, None]
    t = coupled_geometry.basis(lat, d.pairs)*phase[:, None, None, None]
    b = coupled_shift.harmonics(lat, 1, response.orders[3])
    shift = np.stack((1j*b[0], b[1], b[2]), axis=-1)*phase[:, None, None]
    return f, t, shift


def geometry(response, column, z, swap):
    """Exchange angular planes with the shift sign fixed by reversal of passage."""
    f, t, shifts = basis(response, z)
    d = response.d
    u = d.scale*(column.conj() if swap else column)
    h = (f@u[d.r:d.r+d.m]).reshape(z.shape)
    q = np.einsum("nkij,k->nij", t, u[d.q]).reshape(z.shape+(3, 3))
    b = np.einsum("nki,k->ni", shifts, u[d.r+d.m:]).reshape(z.shape+(3,))
    if swap:
        q = q[..., [0, 2, 1], :][..., [0, 2, 1]]*np.outer([-1, 1, 1], [-1, 1, 1])
        b = b[..., [0, 2, 1]]*[1, -1, -1]
    return h, q, b


def first_order(grid, column):
    """Sample both positive modes with independent angular origins."""
    h, q, shift, velocity = {A: [], B: []}, {A: [], B: []}, {A: [], B: []}, []
    for t in grid.times:
        z, w, v = grid.orbit(t)
        velocity.append(v)
        for key, coord in ((A, z), (B, w)):
            lapse, tensor, beta = geometry(grid.response, column, coord, key == B)
            h[key].append(lapse)
            q[key].append(tensor)
            shift[key].append(dot(beta, v))
    def pair(modes):
        return conjugates({k: np.stack(x) for k, x in modes.items()})
    return np.stack(velocity), pair(h), pair(q), pair(shift)


def transport(grid, fields, z, both=True):
    """All paths back to (1,0) through third order at the growing frequency."""
    v, hh, qq, bb = fields
    keys = list(hh) if both else [A, neg(A)]
    mid = [add(A, neg(j)) for j in keys]
    h = {i: hh[i] for i in keys}
    q = {i: qq[i] for i in keys}
    u = {i: mv(q[i], v) for i in keys}
    l = {i: -.5*dot(v, u[i]) for i in keys}

    def freq(i, order):
        return (i[0]-i[1])*z.real+1j*order*z.imag

    g1 = {i: grid.jet(l[i]+h[i]-bb[i], i) for i in keys}
    b1 = {i: grid.invert(grid.direct(g1[i], i), i, freq(i, 1)) for i in keys}
    jets = {i: grid.jet(b1[i], i) for i in keys}
    # L = sqrt(v exp(-Q) v), H/P = (1+h)L - beta.v, U = I(1+h)/L
    f1 = {i: b1[i]+grid.i0*(h[i]-l[i]) for i in keys}
    l2, g2, b2, f2, j2 = {}, {}, {}, {}, {}
    for k in mid:
        ij = [(i, j) for i, j in product(keys, repeat=2) if add(i, j) == k]
        l2[k] = sum(.25*dot(u[i], u[j])-.5*l[i]*l[j] for i, j in ij)
        g2[k] = grid.jet(l2[k]+sum(h[i]*l[j] for i, j in ij), k)
        source = grid.direct(g2[k], k)+sum(grid.advect(jets[i], i, g1[j], j) for i, j in ij)
        b2[k] = grid.invert(source, k, freq(k, 2))
        f2[k] = b2[k]-grid.i0*l2[k]+sum(b1[i]*h[j]-f1[i]*l[j] for i, j in ij)
        j2[k] = grid.jet(b2[k], k)

    triples = [(i, j, k) for i, j, k in product(keys, repeat=3) if add(i, add(j, k)) == A]
    pairs = [(i, add(A, neg(i))) for i in keys]
    l3 = (-sum(dot(u[i], mv(q[j], u[k])) for i, j, k in triples)/12
          -sum(l[i]*l2[j] for i, j in pairs))
    ham3 = l3+sum(h[i]*l2[j] for i, j in pairs)
    terms = {j: grid.invert(grid.advect(j2[j], j, g1[i], i)
                            +grid.advect(jets[i], i, g2[j], j), A, freq(A, 3)) for i, j in pairs}
    b3 = sum(terms.values())+grid.invert(grid.direct(grid.jet(ham3, A), A), A, freq(A, 3))
    f3 = b3-grid.i0*l3+sum(b2[j]*h[i]-f1[i]*l2[j]-f2[j]*l[i] for i, j in pairs)
    lapse = b3+grid.i0*l3+sum(b2[j]*l[i]+b1[i]*l2[j] for i, j in pairs)
    # Contract the variation of exp(-Q) against symmetric test tensors.
    stress = -outer(v, v)*f3[..., None, None]
    stress += sum(outer(v, u[i])*f2[j][..., None, None] for i, j in pairs)
    for i, j, k in triples:
        jk = mv(q[j], u[k])
        stress -= (2*outer(v, jk)+outer(u[j], u[k]))*(f1[i]/6)[..., None, None]
        stress += (outer(v, mv(q[i], jk))+outer(u[i], jk))*(grid.i0/12)[..., None, None]
    # Compare mean canonical energy and conserved angular momentum changes.
    checks = dict(mean_imaginary=np.max(abs(b2[O].imag)), first_conjugacy=abs(b1[A]-b1[neg(A)].conj()).max())
    mean = np.array([grid.average(b2[O]*x).real for x in (1., grid.x, grid.y)])
    return SimpleNamespace(velocity=v, lapse=lapse, stress=.5*stress, brightness=b3, terms=terms,
                           first=b1[A], first_all=b1, frequency=z, mean=mean, checks=checks, g1=g1[A][0], second=b2,
                           direct=ham3)


def project(grid, results):
    """Project the returned canonical energy, pressure and momentum on the parent."""
    d = grid.response.d
    output = [np.zeros((len(d.g), 3+len(s.terms)), complex) for s in results]
    wt = grid.weights.ravel()/grid.steps
    for j, t in enumerate(grid.times):
        z, _, v = grid.orbit(t)
        f, tensor, shift = basis(grid.response, z)
        vel = v.reshape(-1, 3)
        tests = np.column_stack((f, -.5*np.einsum("nkij,ni,nj->nk", tensor, vel, vel),
                                 -np.einsum("nki,ni->nk", shift, vel)))
        indices = np.r_[d.r:d.r+d.m, d.q.start:d.q.stop, d.r+d.m:len(d.g)]
        for out, s in zip(output, results, strict=True):
            bright = np.column_stack([b[j].ravel() for b in (s.first, s.brightness, *s.terms.values(), s.brightness)])
            out[indices] += tests.conj().T@(wt[:, None]*bright)
            out[d.r:d.r+d.m, 1] += f.conj().T@(wt*(s.lapse[j]-s.brightness[j]).ravel())
            nonlinear = s.stress[j]+.5*outer(v, v)*s.brightness[j, ..., None, None]
            out[d.q, 1] += np.einsum("nkij,nij,n->k", tensor.conj(), nonlinear.reshape(-1, 3, 3), wt)
    return [d.scale[:, None]*out for out in output]
