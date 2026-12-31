"""Axial shift acting on arbitrary angular textures about the initial child axis."""
import numpy as np
from numpy.polynomial.legendre import legvander, legder, legval
from scipy.sparse import csr_matrix, vstack
from scipy.special import roots_legendre

from . import localization_motion as lm, mixed_induction as mi, relaxation_spin as spin
from .gap_metric import require


def vertices(sol, limit, count):
    pat = sol.contact
    nodes, weights = spin.quadrature(48)
    t = np.cos(nodes)
    slope = legval(t, legder(np.eye(count+1))).T[:, 1:]
    # Remove the uniform one-form source on the rigid rotation.
    mean = weights@(legvander(t, count)[:, 1:]-(t*(1-t*t)/3)[:, None]*slope)
    cost = weights*(1-t*t)**2*np.pi**2*pat.r*pat.ratio**2
    gram = np.stack([slope.T@((cost*y)[:, None]*slope) for y in (1, 1-t*t)])
    n, i, j = lm.modes(limit).T
    order = 2*limit+count+3
    v, w = roots_legendre(order)
    v = (1+v)/2
    radial = np.stack([lm.polynomial(int(a), int(b), int(c), v) for a, b, c in zip(n, i, j)])
    alpha = 2*np.pi*np.arange(order)/order
    z = np.sqrt(v[:, None, None])*np.exp(1j*alpha[None, :, None])
    y = np.sqrt(1-v[:, None, None])*np.exp(1j*alpha[None, None, :])
    t, x1, x2, x3 = np.broadcast_arrays(z.real, y.imag, y.real, z.imag)
    w1, w2, w3 = -x3*x1-t*x2, -x3*x2+t*x1, x1*x1+x2*x2
    u = i+j-n
    ua = u[:, None]-u
    ub = (i-j)[:, None]-(i-j)

    def compress(f):
        ft = np.fft.fft2(f, axes=(1, 2), norm="forward")
        return np.einsum("v,iv,jv,vij->ij", w/2, radial, radial, ft[:, ua, ub])

    basis = legvander(t, count)[..., 1:]-mean
    slope = np.moveaxis(legval(t, legder(np.eye(count+1)))[1:], 0, -1)
    gen = (j-i).repeat(4)+np.tile(mi.S[2].diagonal()/2, len(n))
    matrices = []
    for k in range(count):
        ds = slope[..., k]/4
        H = np.kron(compress(basis[..., k]), np.eye(4))*gen
        H += np.kron(compress(-t*w3*ds), mi.S[2])
        for term in (H, np.kron(compress(-x2*w3*ds), mi.S[0])+np.kron(compress(x1*w3*ds), mi.S[1]),
                     np.kron(compress(x3*w2*ds), mi.S[0])+np.kron(compress(-x3*w1*ds), mi.S[1])):
            term[abs(term) < 1.e-12] = 0.
            require(np.max(abs(term-term.conj().T)) < 1.e-10 and
                    np.max(abs(term*(gen[:, None]-gen))) < 1.e-10, "axial symmetry")
            matrices.append(csr_matrix(term))
    return vstack(matrices, format="csr"), gram


class Frame:
    def __init__(self, sol, limit, count):
        self.count = count
        if count:
            self.op, self.gram = vertices(sol, limit, count)

    def shift(self, state, coeff):
        if not self.count:
            return np.zeros_like(state), 0., np.zeros(4)
        x = state.reshape(-1, 2)
        actions = (self.op@x).reshape(self.count, 3, -1, 2)
        sources = np.einsum("ij,klij,j->kl", x.conj(), actions, [1, -1]).real
        vertex = np.r_[1., coeff[:2]]
        source = sources@vertex
        beta = np.linalg.solve(np.einsum("k,kij->ij", coeff[2:], self.gram), source)
        h = np.einsum("k,l,klij->ij", beta, vertex, actions)
        grad = np.r_[beta@sources[:, 1:], -.5*np.einsum("i,kij,j->k", beta, self.gram, beta)]
        return h.reshape(state.shape), source@beta/2, grad
