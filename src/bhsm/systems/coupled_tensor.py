"""Reciprocal matter and electromagnetic couplings to two families of transverse tensors."""
import numpy as np

from . import coupled_vertex as cv, selection_modes as sm
from .circulation_moving import tdot
from .gap_metric import require


def real(values):
    require(np.max(np.abs(values.imag), initial=0.) < 1.e-10, "real positive-angle tensor convention")
    return values.real


def matter(mode, state, ts):
    """Contract each spin transition with all tensors, differentiating the stationary row."""
    x, z, _, _ = cv.frame(mode)
    a = mode.a
    p = a.fields(state[-1])[1]
    out = np.empty((len(mode.D), ts.shape[1]))
    tests = (-.5*a.w[:, None, None, None]*ts.conj()).transpose(0, 2, 3, 1)
    for i, (weight, r, s, rows, grad) in enumerate(cv.background(mode, state)):
        def orbital(angle, radius, potential):
            return tuple(((angle+k)/radius-radius*potential)[:, None]*v
                         for k, v in enumerate(rows))
        axes = grad, orbital(r, x, p), orbital(s, z, p[::-1])
        for j, side in enumerate((1, -1)):
            idx = 2*i+j
            sector, vec = mode.sectors[idx]
            start, end = mode.cuts[idx:idx+2]
            phase = np.array([1j*side, 1., 1.])
            contractions = tests*np.outer(phase, phase)[None, :, :, None]
            basis = real(contractions).reshape(-1, ts.shape[1])
            # The first factor of i is from the radial current and the second
            # from differentiating the bra. Both reverse for the conjugate sector.
            currents = np.empty((end-start, len(x), 3, 3))
            for row, col in enumerate(vec.T):
                pert = sector.rows(col)
                for k, deriv in enumerate(axes):
                    currents[row, :, :, k] = np.array(sm.products(x, z, deriv, pert)[1:]).T
            out[start:end] = weight*(currents.reshape(end-start, -1)@basis)
    return out


def fields(mode, state, ts):
    """Linear Maxwell, Gauss and explicit covariant-potential stress coefficients."""
    x, z, _, _ = cv.frame(mode)
    k, w, lam = len(mode.L), mode.a.w, mode.a.lam
    s, y = state[0], mode.a.y
    f, df = sm.toroidal(y, 1, k)
    g, dg = sm.radial(y, 1, 0, k)
    tor = z[:, None]*f
    pr = tor/x[:, None]/mode.omega[:k]
    ph = -2*x[:, None]*((1-y[:, None])*df-f)/mode.omega[:k]
    zero = np.zeros_like(tor)
    wave = np.concatenate([np.stack((zero, zero, tor), axis=1),
                           np.stack((1j*pr, ph, zero), axis=1)], axis=2)
    curl = np.roll(wave, k, axis=2)*mode.omega
    grad = np.stack(((2*x*z)[:, None]*dg, 1j*g/x[:, None], zero), axis=1)

    def pair(left, right):
        load = np.einsum("y,yijz,yz->yji", w, ts.conj(), left)
        return np.einsum("yji,yjk->ki", load, right)

    e, b, current = np.zeros((3, len(w), 3))
    e[:, 0] = s["electric"]
    b[:, 1], b[:, 2] = s["b1"], s["b2"]
    current[:, 1], current[:, 2] = x*s["current1"], z*s["current2"]
    gauss = -mode.R.T@(pair(e, grad)/mode.L[:, None])
    magnetic = pair(b, curl)/lam
    explicit = pair(current, wave)/2
    displacement = pair(e, 1j*wave)/lam
    return real(gauss), real(magnetic), real(explicit), real(displacement)


def vertex(mode, state, ts):
    """Hamiltonian matrix mapping all tensor amplitudes to physical (sideband, A, P) rows."""
    if ts.shape[1] == 0:
        return np.empty((len(mode.D)+2*len(mode.omega), 0))
    gauss, mag, current, displacement = fields(mode, state, ts)
    return np.vstack((matter(mode, state, ts)+gauss, mag+current, displacement))


def stress(state, lam):
    """Optical charged stress and Maxwell dyad, excluding the neutral paths."""
    s = state[0]
    total = np.zeros((len(s["pressure"]), 3, 3))
    total[:, 0, 0], total[:, 1, 1], total[:, 2, 2] = s["pressure"], s["p11"], s["p22"]
    total[:, 1, 2] = total[:, 2, 1] = s["p12"]
    dyad = np.zeros_like(total)
    dyad[:, 0, 0] = s["electric"]**2
    dyad[:, 1, 1] = s["b1"]**2
    dyad[:, 2, 2] = s["b2"]**2
    dyad[:, 1, 2] = dyad[:, 2, 1] = s["b1"]*s["b2"]
    return total, dyad/lam


def spin_connection(ts, curls, weights):
    """Spatial spin connection in the symmetric frame, with signed chirality in weights."""
    entry = np.einsum("y,yijk,yljk->il", weights, ts.conj(), curls)
    return (entry+entry.conj().T)/16


def static(mode, state, number, ts):
    """Mixed lapse and shear coefficients, followed by the full charged shear Hessian."""
    count, rem = divmod(ts.shape[1], 2)
    require(rem == 0, "ordered pairs of tensor curl partners")
    a = mode.a
    total, dyad = stress(state, a.lam)
    kinetic = total-state[0]["field"][:, None, None]*np.eye(3)+dyad
    profiles = sm.radial(a.y, 1, 0, number+1)[0]
    mixed = -.5*np.einsum("y,yi,yljk,yjk->il", a.w, profiles, ts.conj(), total)
    # exp(-h/2) in the mechanical triad, exp(h) on the two canonical Maxwell densities.
    coeff = kinetic/4+dyad/2
    direct = np.einsum("y,yijk,yljk->il", a.w, ts.conj(), ts@coeff[:, None])
    rates = np.tile(4+2*np.arange(count), 2)
    curls = np.roll(ts, count, axis=1)*rates[None, :, None, None]
    chi = sum(w*(tdot(u, u)+tdot(d, d))
              for w, _, _, (u, d), _ in cv.background(mode, state))
    axial = spin_connection(ts, curls, a.w*chi)
    return real(mixed), real(direct+axial)
