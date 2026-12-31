"""Optical pressure load and causal linear return on all five quadratic harmonics."""
from itertools import product

import numpy as np

from . import timing_kinetic as kin
from . import timing_pressure as pressure
from .gap_metric import require


def frequency(key, z):
    """Second harmonic complex frequency with the original two real field images."""
    return (key[0]-key[1])*z.real+2j*z.imag


def _sources(grid, fields, cache, key, z):
    """Transport first and second brightness and form the physical test rows."""
    vel, h, q, beta_v = fields
    if "first" not in cache:
        b1, g1 = {}, {}
        for i in h:
            g = h[i]-beta_v[i]-.5*kin.dot(vel, kin.mv(q[i], vel))
            g1[i] = grid.jet(g, i)
            first_freq = (i[0]-i[1])*z.real+1j*z.imag
            b1[i] = grid.invert(grid.direct(g1[i], i), i, first_freq)
        cache.update(first=b1, second={}, metric_jets=g1,
                     first_jets={i: grid.jet(x, i) for i, x in b1.items()})
    ij = [(i, j) for i, j in product(h, repeat=2) if kin.add(i, j) == key]
    e, g, trace, strain = pressure.terms(ij, grid, fields, cache["first"])
    if key not in cache["second"]:
        rhs = grid.direct(grid.jet(g, key), key)
        for i, j in ij:
            rhs += grid.advect(cache["first_jets"][i], i, cache["metric_jets"][j], j)
        cache["second"][key] = grid.invert(rhs, key, frequency(key, z))
    b2 = cache["second"][key]
    diag = [strain(b2, i, i) for i in range(3)]
    err = np.max(abs(sum(diag)-trace+.5*b2))
    tests = np.stack(diag+[2*strain(b2, i, j) for i, j in ((0, 1), (0, 2), (1, 2))], axis=-1)
    return e+b2, b2, tests, err


def _columns(grid, basis, t):
    """Hamiltonian derivative at phase t with conjugate reflection at pi-t."""
    a, b, vel = grid.orbit(t)
    m, n = basis.key
    phase = ((a/abs(a))**m*(b/abs(b))**n).reshape(-1, 1)
    f, shift, tensor = basis.evaluate((abs(a)**2).ravel())
    v = vel.reshape(-1, 3)
    tv = np.einsum("nkij,nj->nki", tensor, v)
    fields = np.column_stack((f, -np.einsum("nki,ni->nk", shift, v),
                              -.5*np.einsum("nki,ni->nk", tv, v)))
    components = tensor[:, :, [0, 1, 2, 0, 0, 1], [0, 1, 2, 1, 2, 2]]
    return phase*fields, tv, phase[:, :, None]*components


def _project(grid, basis, sources):
    """Real direct Hessian, complex load and half-period vertex samples."""
    energy, momentum, strain, _ = sources
    ns, nb, nt = basis.count, len(basis.omega), len(basis.kappa)
    dim = ns+nb+nt
    load = np.zeros(dim, complex)
    direct = np.zeros((dim, dim))
    steps = grid.steps//2
    wt = grid.weights.ravel()/grid.steps
    wf = wt*grid.i0.ravel()
    samples = np.empty((steps, len(wt), dim), complex)
    q = slice(ns+nb, dim)
    # For even total order, reflecting t -> pi-t conjugates vertices.
    # The uncontracted tensor also reverses sign on each mixed radial component.
    parity = np.array([1, 1, 1, -1, -1, 1])
    for i, tau in enumerate(grid.times[:steps]):
        fields, tv, tensor = _columns(grid, basis, tau)
        samples[i] = fields
        for j, tests, tt in ((i, fields.conj(), tensor.conj()), (-1-i, fields, parity*tensor)):
            load[:ns] += tests[:, :ns].T@(wt*energy[j].ravel())
            load[ns:ns+nb] += tests[:, ns:ns+nb].T@(wt*momentum[j].ravel())
            load[q] += np.einsum("nki,ni,n->k", tt, strain[j].reshape(-1, 6), wt)
        signed = (2*wf[:, None]*fields[:, q]).conj().T
        direct[q, :ns] += (signed@fields[:, :ns]).real
        direct[q, q] -= (signed@fields[:, q]).real
        for component in np.moveaxis(tv, -1, 0):
            direct[q, q] += (component.conj().T@(wf[:, None]*component)).real
    direct[:ns, q] = direct[q, :ns].T
    return direct, load, samples


def _susceptibility(grid, basis, samples, z):
    """Real Fourier vertices, signed orbit residues, complex causal denominator."""
    m, n = basis.key
    half, npoints, dimension = samples.shape
    limit = abs(m)+abs(n)+2*(basis.count-1)
    require(limit < grid.steps, "resolve the largest optical vertex frequency")
    k = np.arange(-limit, limit+1, 2)
    angle = k[:, None]*grid.times[None, :half]
    flat = samples.reshape(half, -1)
    modes = (np.cos(angle)@flat.real+np.sin(angle)@flat.imag)/half
    slopes = (m*grid.dx+n*grid.dy).ravel()
    common = (4*grid.i0+grid.x*grid.dx+grid.y*grid.dy).ravel()
    ret = np.zeros((dimension, dimension), complex)
    for j, v in zip(k, modes.reshape(-1, npoints, dimension), strict=True):
        weight = grid.weights.ravel()*(j*common-slopes)
        ret += (v.T@(weight[:, None]*v))/(frequency(basis.key, z)-j)
    return ret


def optical(grid, fields, cache, basis, z, saved):
    """Unscaled rows in lapse, transverse shift, TT order. Use one cache per grid and tangent."""
    key = basis.key
    require(key in pressure.KEYS, "second-order sector")
    sources = _sources(grid, fields, cache, key, z)
    direct, load, tests = _project(grid, basis, sources)
    matrix = direct+_susceptibility(grid, basis, tests, z)
    index = list(map(tuple, saved["keys"])).index(key)
    old = np.asarray(saved["profiles"])[index, saved["rows"].index("lapse")]@[1., 1j]
    n = min(len(old), basis.count)
    checks = dict(trace=sources[-1], saved_lapse=np.max(abs(load[:n]-old[:n])),
                  symmetric=np.max(abs(matrix-matrix.T)))
    require(max(checks.values()) < 1.e-6, "stored optical rows, stress trace and reciprocity")
    load[:n] = old[:n]
    return (matrix+matrix.T)/2, load, checks
