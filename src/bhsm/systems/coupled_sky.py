"""Shared ray residues and direct terms for the two tensor families."""
import numpy as np

from . import coupled_geometry as geometry
from . import coupled_rays as rays
from .gap_metric import require


def _sample(t, x, y, a, b, number, count, N):
    """Hamiltonian vertices at one phase of the reference flight."""
    e = np.exp(1j*t)
    z, dz = a*e+b*e.conjugate(), 1j*(a*e-b*e.conjugate())
    lat = abs(z)**2
    r, s = np.sqrt(lat), np.sqrt(1-lat)
    v = np.column_stack(((z.conj()*dz).real/(r*s), x/r, y/s))
    other = rays.vertices(z, dz, x, y, number, count)
    T = geometry.basis(lat, N)
    tv = np.einsum("ntij,nj->nti", T, v)
    tensor = -.5*(z/r)[:, None]*np.einsum("nti,ni->nt", tv, v)
    all_fields = np.column_stack((other[:, :number+1], tensor, other[:, number+2:]))
    return all_fields, tv


def _add_direct(out, fields, tv, wf, lapse, shear):
    """Fixed-covector Hessian for an exponential transverse spatial strain."""
    q = fields[:, shear]
    test = (wf[:, None]*q).conj().T
    out[shear, lapse] += (test@fields[:, lapse]).real
    out[shear, shear] -= (test@q).real
    for col in np.moveaxis(tv, -1, 0):
        out[shear, shear] += .5*(col.conj().T@(wf[:, None]*col)).real


def kernels(state, gamma, number, count, order, N):
    """Return the common pole matrices and direct metric Hessian in optical units.

    Order is lapse (including dipole), N odd and N even tensors, toroidal shift,
    poloidal shift. The quarter-orbit samples avoid polar coordinate singularities.
    """
    require(number >= 0 and count >= 0 and N >= 1, "nonempty tensor basis")
    x, y, a, b, w, f, drive, slope = rays._grid(state, gamma, order)
    lapse = slice(0, number+1)
    shear = slice(number+1, number+1+2*N)
    dim = shear.stop+2*count
    out = np.zeros((dim, dim))
    # The largest odd tensor frequency is 2*N-1. Allow one further order
    # for direct products in which each tensor has only one v contraction.
    half = 2*max(number+1, count, N)
    steps = max(half//2, N+1)
    phase = (np.arange(steps)+.5)*np.pi/(2*steps)
    harmonics = np.empty((steps, len(x), dim), complex)
    for i, t in enumerate(phase):
        fields, tv = _sample(t, x, y, a, b, number, count, N)
        _add_direct(out, fields, tv, w*f/steps, lapse, shear)
        harmonics[i] = fields
    out[lapse, shear] = out[shear, lapse].T
    # Translation by pi negates the harmonic and reflection conjugates it.
    # Average the four images analytically for each odd frequency.
    keys = np.arange(1-half, half, 2)
    samples = harmonics.reshape(steps, -1)
    angle = keys[:, None]*phase
    coeff = ((np.cos(angle)/steps)@samples.real+(np.sin(angle)/steps)@samples.imag)
    blocks = {}
    for k, v in zip(keys, coeff.reshape(len(keys), len(x), dim), strict=True):
        block = v.T@((w*(k*drive-slope))[:, None]*v)
        blocks[int(k)] = (block+block.T)/2
    return blocks, (out+out.T)/2


def residues(state, gamma, number, count, order, N):
    return kernels(state, gamma, number, count, order, N)[0]


def static(state, gamma, number, count, order, N):
    return kernels(state, gamma, number, count, order, N)[1]
