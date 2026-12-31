"""Reusable optical source projections at the second order of the saved deformation."""
from itertools import product

import numpy as np

from . import timing_kinetic as kin
from .gap_metric import require
from .selection_modes import radial


KEYS = (kin.O, (2, 0), (0, 2), (1, 1), (1, -1))
NAMES = ("population", "lapse", "shift_phi", "shift_psi", "strain_phi", "strain_psi", "strain_cross")
COUNT = 8


def terms(ij, grid, fields, b1):
    """Direct variations and all symmetric components of the strain derivative."""
    v, h, q, _ = fields
    u = {i: kin.mv(q[i], v) for i in b1}
    l = {i: -.5*kin.dot(v, u[i]) for i in b1}
    l2 = sum(.25*kin.dot(u[i], u[j])-.5*l[i]*l[j] for i, j in ij)
    g2 = l2+sum(h[i]*l[j] for i, j in ij)
    e1 = {i: b1[i]+grid.i0*l[i] for i in b1}
    f1 = {i: b1[i]+grid.i0*(h[i]-l[i]) for i in b1}
    e2 = grid.i0*l2+sum(b1[i]*l[j] for i, j in ij)
    f2 = -grid.i0*l2+sum(b1[i]*h[j]-f1[i]*l[j] for i, j in ij)
    trace = -.5*(e2+sum(h[i]*e1[j] for i, j in ij))
    # Store the v v, v w and u u contributions separately to avoid a full rank-two grid.
    mixed = sum(f1[i][..., None]*u[j]-grid.i0[..., None]*kin.mv(q[i], u[j])/3 for i, j in ij)
    def strain(b2, r, s):
        value = -(b2+f2)*v[..., r]*v[..., s]
        value += .5*(v[..., r]*mixed[..., s]+v[..., s]*mixed[..., r])
        value -= grid.i0*sum(u[i][..., r]*u[j][..., s] for i, j in ij)/6
        return .5*value
    return e2, g2, trace, strain


def second_psi(grid, fields, b1, g2, z):
    """The second psi harmonic is absent from the return to the first phi mode."""
    v, h, q, bv = fields
    b = kin.B
    key = (0, 2)
    g = h[b]-bv[b]-.5*kin.dot(v, kin.mv(q[b], v))
    src = grid.direct(grid.jet(g2, key), key)+grid.advect(grid.jet(b1[b], b), b, grid.jet(g, b), b)
    return grid.invert(src, key, -2*z.conjugate())


def project(grid, key, arrays):
    """Pair each optical row with eight smooth scalar weights in the indicated sector."""
    m, n = key
    ans = np.zeros((COUNT, len(arrays)), complex)
    for t, tau in enumerate(grid.times):
        z, w, _ = grid.orbit(tau)
        phase = (z/abs(z))**m*(w/abs(w))**n
        basis = radial((abs(z)**2).ravel(), m, n, COUNT)[0]
        sources = np.column_stack([a[t].ravel() for a in arrays])
        ans += basis.T@((grid.weights*phase.conj()).reshape(-1, 1)*sources)
    return ans.T/grid.steps


def sector(grid, fields, s, key):
    """Canonical population, clock, two Killing shifts and three trace-free strains."""
    b1 = s.first_all
    ij = [(i, j) for i, j in product(b1, repeat=2) if kin.add(i, j) == key]
    correction, g2, trace, strain = terms(ij, grid, fields, b1)
    if key == (0, 2):
        b2 = second_psi(grid, fields, b1, g2, s.frequency)
    else:
        b2 = s.second[key]
    trace = trace-.5*b2
    tt = [strain(b2, i, i) for i in range(3)]
    err = np.max(abs(sum(tt)-trace))
    z = grid.a*np.exp(1j*grid.times[:, None, None])+grid.b*np.exp(-1j*grid.times[:, None, None])
    lat = abs(z)**2
    arrays = [b2, b2+correction, -grid.x*b2, -grid.y*b2, lat*(tt[1]-trace/3),
              (1-lat)*(tt[2]-trace/3), np.sqrt(lat*(1-lat))*strain(b2, 1, 2)]
    return project(grid, key, arrays), err


def audit(grid, fields, s):
    """Full-precision real and imaginary pairs, indexed by sector, row and radial degree."""
    out, trace = {}, []
    for key in KEYS:
        out[key], err = sector(grid, fields, s, key)
        trace.append(err)
    mean = out[kin.O]
    checks = dict(trace=max(trace), mean_reality=np.max(abs(mean.imag)),
                  totals=np.max(abs(mean[[0, 2, 3], 0]-s.mean*[1, -1, -1])))
    signs = np.array([1, 1, -1, -1, 1, 1, 1])[:, None]*(-1.)**np.arange(COUNT)
    mirror = signs*out[(0, 2)][[0, 1, 3, 2, 5, 4, 6]].conj()
    checks["double_exchange"] = np.max(abs(out[(2, 0)]-mirror))
    torque = -2*grid.average((s.first*s.g1.conj()).imag)
    checks["torque"] = abs(torque+2*s.frequency.imag*mean[2, 0])
    require(max(checks.values()) < 1.e-8, "optical pressure trace and canonical momentum")
    return dict(orders=COUNT, keys=list(KEYS), rows=NAMES, checks=checks,
                profiles=np.stack([np.stack((a.real, a.imag), axis=-1) for a in out.values()]),
                full_source=False, second_geometry_supplied=False)
