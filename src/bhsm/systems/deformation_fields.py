"""Physical fields and test conventions for the forced angular equations."""
from types import SimpleNamespace as NS
import numpy as np

from . import selection_modes as sm, coupled_geometry as geo, coupled_shift as shift
from . import timing_kinetic as kin

A, B, O, neg, add = kin.A, kin.B, kin.O, kin.neg, kin.add
EVEN = (O, (2, 0), (0, 2), (1, 1), (1, -1))
NAMES = ("u", "h", "b", "q", "V", "A", "P", "L")
FIELDS = ("u", "h", "b", "q", "ur", "hr", "br", "qr", "V", "A", "D", "B", "gradV")


def background(response):
    """Static optical fields on the common radial quadrature."""
    a, state, gamma = response.p.mode.a, response.state, response.p.gamma
    y = a.y
    x, t = np.sqrt(y), np.sqrt(1-y)
    V, p = a.fields(state[-1])[:2]
    zero = y*0
    f = state[0]
    u, du, _, delta = state[1]
    return NS(y=y, w=a.w, S=1+gamma*u, Sr=2*x*t*gamma*du, gamma=gamma,
              ell=1.5+gamma*delta, mu=a.mu, lam=a.lam, state=state, a=a,
              V=V, A=np.stack((zero, x*p, t*p[::-1]), 1),
              D=np.stack((f["electric"], zero, zero), 1), B=np.stack((zero, f["b1"], f["b2"]), 1),
              J=np.stack((zero, x*f["current1"], t*f["current2"]), 1))


def derivative(bg, key, values):
    """Differentiate components with their polar square roots removed."""
    y, w = bg.y, bg.w
    d = kin.legendre_derivatives(2*y-1, 2*w)
    out = np.empty_like(values)
    for tail in np.ndindex(values.shape[2:]):
        parity = (key[0]+sum(i != 2 for i in tail)) % 2, (key[1]+sum(i != 1 for i in tail)) % 2
        idx = (slice(None), slice(None), *tail)
        out[idx] = (4*np.sqrt(y*(1-y)))[:, None]*(d[parity]@values[idx])
    return out


def gradient(y, key, f, radial):
    return np.stack((radial, 1j*key[0]*f/np.sqrt(y[:, None]),
                     1j*key[1]*f/np.sqrt(1-y[:, None])), axis=-1)


def vector_gradient(y, key, v, dr):
    """Frame derivatives, derivative direction first."""
    x, t = np.sqrt(y)[:, None, None], np.sqrt(1-y)[:, None, None]
    rot = np.zeros((2, 3, 3))
    rot[0, 1, 0] = rot[1, 2, 0] = 1.
    rot[0, 0, 1] = rot[1, 0, 2] = -1.
    return np.stack((dr, (1j*key[0]*v+t*(v@rot[0].T))/x,
                     (1j*key[1]*v-x*(v@rot[1].T))/t), axis=-2)


def sections(counts):
    a = np.cumsum([0]+counts)
    return NS(**{s: slice(l, r) for s, l, r in zip(NAMES, a[:-1], a[1:])},
              m=a[4], size=a[-1])


def arrays(bg, ix, key, z, f, b, q, v, grad, wave, curl, lap):
    """Assemble unscaled coordinate columns. P has displacement i times the vector."""
    n, m = len(bg.y), ix.size
    def zero(*axes):
        return np.zeros((n, m, *axes), complex)
    out = NS(key=key, z=z, ix=ix, lap=lap)
    for name in ("u", "h", "V"):
        setattr(out, name, zero())
    for name in ("b", "A", "B", "gradV", "D"):
        setattr(out, name, zero(3))
    out.q = zero(3, 3)
    out.u[:, ix.u] = out.h[:, ix.h] = f
    out.b[:, ix.b], out.q[:, ix.q] = b, q
    out.V[:, ix.V], out.gradV[:, ix.V] = v, grad
    out.A[:, ix.A], out.B[:, ix.A] = wave, curl
    out.D[:, ix.P] = 1j*wave
    out.D[:, ix.L] = -grad/np.sqrt(lap)[None, :, None]
    for name in ("u", "h", "b", "q"):
        x = getattr(out, name)
        d = np.zeros_like(x)
        s = getattr(ix, name)
        d[:, s] = derivative(bg, key, x[:, s])
        setattr(out, name+"r", d)
    return out


def select(fields, selection, reverse=False, test=False):
    """Select test columns, or reverse a physical Fourier coefficient."""
    out = NS(key=fields.key, z=fields.z)
    for name in FIELDS:
        x = getattr(fields, name)
        if selection is not None:
            x = x[:, selection]
        setattr(out, name, x.conj() if reverse else x)
    if reverse:
        out.key = neg(fields.key)
        out.z = -fields.z if test else -np.conj(fields.z)
    return out


def synthesize(tests, coeffs):
    out = NS(key=tests.key, z=tests.z)
    for name in FIELDS:
        setattr(out, name, np.einsum("ij...,j->i...", getattr(tests, name), coeffs))
    return out


def fundamental(bg, response, z):
    """Coordinates of the first-axis comparison, with electric constraint restored."""
    d, mode, y = response.d, response.p.mode, bg.y
    n, k, l = d.m, response.orders[3], len(mode.L)
    f, df = sm.radial(y, 1, 0, l)
    grad = gradient(y, A, f, (2*np.sqrt(y*(1-y)))[:, None]*df)
    def harmonics(count):
        r, x, t = shift.harmonics(y, 1, count)
        return np.stack((1j*r, x, t), axis=-1)
    wave = harmonics(l)
    curl = np.roll(wave, l, axis=1)*mode.omega[None, :, None]
    ix = sections([n, n, 2*k, 2*d.pairs, l, 2*l, 2*l, l])
    return arrays(bg, ix, A, z, f[:, :n], harmonics(k), geo.basis(y, d.pairs),
                  f, grad, wave, curl, mode.L)


def first_fields(bg, response, tests, column):
    """Lapse, two shears and canonical electric projection of the saved column."""
    d, m, ix = response.d, response.p.mode, tests.ix
    x = d.scale*column
    coeff = np.zeros(ix.size, complex)
    coeff[ix.u][1:] = x[d.s:d.q.start]
    coeff[ix.h], coeff[ix.b] = x[d.r:d.r+d.m], x[d.r+d.m:]
    coeff[ix.q] = x[d.q]
    coeff[ix.A], coeff[ix.P] = x[d.n:d.n+d.k], x[d.n+d.k:d.c]
    coeff[ix.L] = bg.lam*(m.R@x[:d.n])/np.sqrt(m.L)
    wave = synthesize(tests, coeff)
    extra = (wave.h[:, None]*bg.D+kin.mv(wave.q, bg.D)-np.cross(bg.B, wave.b))
    # Stationarity against the longitudinal displacement gives the scalar potential.
    coeff[ix.V] = -np.einsum("yki,yi,y->k", tests.gradV[:, ix.V].conj(), wave.D+extra, bg.w)/m.L
    phi = synthesize(tests, coeff)
    psi = NS(key=B, z=-tests.z.conjugate())
    for name in FIELDS:
        value = getattr(phi, name)[::-1].conj()
        if name in ("q", "qr"):
            value = value[:, [0, 2, 1]][:, :, [0, 2, 1]]
        if name in ("b", "br", "A", "B", "D", "gradV"):
            value = value[:, [0, 2, 1]]
        if name in ("ur", "hr", "qr", "V", "b"):
            value = -value
        setattr(psi, name, value)
    return {A: phi, B: psi, neg(A): select(phi, None, True), neg(B): select(psi, None, True)}


def even_fields(bg, basis, z):
    """Uniform clock, rigid shifts and constant potential are omitted gauges."""
    y, key = bg.y, basis.key
    f, b, q = basis.evaluate(y)
    nonzero = basis.L > 0
    v, lap = f[:, nonzero], basis.L[nonzero]
    grad = gradient(y, key, v, derivative(bg, key, v))
    n, k, l = len(basis.L), len(basis.omega), len(lap)
    ix = sections([n, n, k, q.shape[1], l, k, k, l])
    fields = arrays(bg, ix, key, z, f, b, q, v, grad, b, b*basis.omega[None, :, None], lap)
    mask = np.ones(ix.size, bool)
    mask[ix.h] = nonzero
    mask[ix.b] = abs(basis.omega) > 2.1
    fields.keep = mask
    return fields
