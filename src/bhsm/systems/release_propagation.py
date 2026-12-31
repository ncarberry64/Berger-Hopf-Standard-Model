"""Resolve free Maxwell transport and the independent currents required at frequency 12."""
import numpy as np

from .gap_metric import require
from .release_packet import M, grid, fields
from .selection_modes import radial


def modes(y, count):
    """Orthonormal complex curl modes with angular phase exp(i m (phi1-phi2)) removed."""
    s = np.sqrt(y*(1-y))
    f, d = radial(y, M, -M, count)
    ell = 2*(M+np.arange(count))
    sigma = np.column_stack((-ell, ell+2)).ravel()
    norm = np.sqrt(2*sigma*(sigma-1))
    basis = np.array([np.repeat(1j*M*f/s[:, None], 2, axis=1),
                      np.repeat(-2*s[:, None]*d, 2, axis=1),
                      np.repeat(f, 2, axis=1)*sigma])/norm
    return sigma, basis


def project(basis, w, field):
    return np.einsum("ijk,ij,j->k", basis.conj(), field, w, optimize=True)


def propagate(data, t):
    sigma, e, b = data
    c, s = np.cos(t*sigma), np.sin(t*sigma)
    return c*e+s*b, c*b-s*e


def rank_test(sigma, e, b, lam):
    """A fixed complex spatial pattern has one direction for both temporal signs."""
    idx = abs(sigma) == 12
    columns = e[idx, None]+1j*sigma[idx, None]*b[idx, None]*np.array([1., -1.])/12
    values = np.linalg.svd(columns, compute_uv=False)
    return dict(curl=sigma[idx].tolist(), determinant=abs(np.linalg.det(columns)),
                energy_by_singular_value=(values**2/(8*lam)).tolist())


def resolve(params, total, lam, count, order):
    """Outside-half energy bracket from a full-space Parseval remainder."""
    y, w = grid(params["width"], order)
    E, B, _ = fields(y, params)
    sigma, basis = modes(y, count)
    e, b = (project(basis, w, F) for F in (E, B))
    energy = (abs(e)**2+abs(b)**2)/(4*lam)
    tail = total-sum(energy)
    require(0 < tail < total, "unresolved energy")
    # Reflection to the other half multiplies each mode by (-1)^k diag(1,-1,1).
    # The common diagonal drops out of its integrated squared norm.
    parity = np.repeat((-1.)**np.arange(count), 2)
    gram = sum((v.conj().T*w)@v for v in basis)
    time = np.linspace(0., 1., 49)
    trace = []
    for t in time:
        pair = propagate((sigma, e*parity, b*parity), np.pi*t)
        outside = sum(np.vdot(v, gram@v).real for v in pair)/(4*lam)
        err = np.sqrt(tail)
        inside = total-tail-outside
        lo = lambda x: max(0., np.sqrt(x)-err)**2
        hi = lambda x: (np.sqrt(x)+err)**2
        trace.append([max(lo(outside), total-hi(inside)), outside,
                      min(hi(outside), total-lo(inside))])
    return dict(radial_count=count, quadrature_per_piece=order, omitted_energy=tail,
                retained_odd_energy=energy[parity < 0].sum(),
                frequency_twelve=rank_test(sigma, e, b, lam), time_over_pi=time.tolist(),
                outside_low_mid_high=trace)


def audit(params, energy, lam):
    result = resolve(params, energy, lam, 72, 192)
    coarse = resolve(params, energy, lam, 36, 112)
    mid = len(result["time_over_pi"])//2
    result["comparison"] = dict(count=36, omitted_energy=coarse["omitted_energy"],
                                outside_half_period=coarse["outside_low_mid_high"][mid])
    require(result["outside_low_mid_high"][mid][0] > .97*energy, "crossing")
    require(result["omitted_energy"] < coarse["omitted_energy"], "refinement")
    require(result["frequency_twelve"]["determinant"] > .01, "two spatial directions")
    return result
