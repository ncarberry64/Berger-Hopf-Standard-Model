"""Hamiltonian optical response to lapse, the mixed shear and transverse shift."""
import numpy as np
from scipy.special import roots_legendre

from .circulation_moving import basis
from .gap_metric import require
from .selection_rays import intensity


def _grid(state, gamma, order):
    """Orbit diamond and the signed optical derivatives, without a gamma factor."""
    u, w = roots_legendre(order)
    p, q = np.meshgrid(u, u, indexing="ij")
    x, y = (p+q)/2, (p-q)/2
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    if state is None or state[3] is None:
        f = np.full_like(x, 1.5/gamma)
        dx = dy = np.zeros_like(x)
    elif hasattr(state[3], "directional_intensity"):
        f, dx, dy = state[3].directional_intensity(1.5/gamma, x, y)
    else:
        f, dx, dy = intensity(state[3], 1.5/gamma, x, y)
    return [v.ravel() for v in (x, y, a, b, np.outer(w, w)/4, f, 4*f+x*dx+y*dy, dx)]


def vertices(z, dz, x, y, number, count):
    """Hamiltonian coefficients along an orbit. x,y are p_phi/P,p_psi/P."""
    lat = abs(z)**2
    f, _ = basis(lat, 1, 0, number+1)
    shear = -.5*y*(-1j*dz-5*x*z)
    columns = [z[:, None]*f, shear[:, None]]
    if count:
        b, db = basis(lat, 1, 1, count)
        tor = (y*z)[:, None]*b
        pol = (1j*dz[:, None]*b+(x*z)[:, None]*(3*b-2*(1-lat[:, None])*db))
        columns.extend((-tor, -pol/(3+2*np.arange(count))))
    return np.column_stack(columns)


def _flight(x, y, a, b, number, count):
    """Only odd frequencies occur. Straight interpolation includes both signs."""
    width = 4*max(number+1, count)
    waves = []
    for t in np.arange(width)*(2*np.pi/width):
        e = np.exp(1j*t)
        z = a*e+b*e.conjugate()
        dz = 1j*(a*e-b*e.conjugate())
        waves.append(vertices(z, dz, x, y, number, count))
    # Conjugation maps a phase to its negative in this orbit convention.
    ft = np.fft.fft(waves, axis=0)/width
    require(np.max(abs(ft.imag)) < 1.e-10, "real orbit coefficients")
    return ft.real


def residues(state, gamma, number, count, order):
    """Signed ray poles, ordered lapse including degree one, shear, toroidal, poloidal."""
    x, y, a, b, w, _, drive, slope = _grid(state, gamma, order)
    coeff = _flight(x, y, a, b, number, count)
    limit = len(coeff)//2
    out = {}
    for k in range(1-limit, limit, 2):
        v = coeff[k]
        block = v.T@((w*(k*drive-slope))[:, None]*v)
        out[k] = (block+block.T)/2
    return out


def static(state, gamma, number, count, order):
    """Canonical second derivatives for F=1+h, spatial exp(qT+c.c.), coordinate shift."""
    x, y, a, b, w, f, _, _ = _grid(state, gamma, order)
    n = number+1
    block = np.zeros((n+1+2*count,)*2)
    # Only lapse-shear and shear-shear terms occur. The latter needs degree four in phase.
    width = max(8, 2*number+4)
    for t in np.arange(width)*(2*np.pi/width):
        e = np.exp(1j*t)
        z = a*e+b*e.conjugate()
        dz = 1j*(a*e-b*e.conjugate())
        lat = abs(z)**2
        u = -1j*dz-5*x*z
        tv2 = ((1-lat+(1-5*lat)**2)*y**2+(1-lat)*abs(u)**2)/4
        block[n, n] += (w*f)@(.5*tv2-.25*abs(y*u)**2)
        lapse = basis(lat, 1, 0, n)[0]
        block[:n, n] += (w*f*(-.5*y*z.conj()*u).real)@lapse
    block[n, :n] = block[:n, n]
    return block/width
