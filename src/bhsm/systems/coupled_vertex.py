"""First transverse tensor in the charged Hamiltonian and the spinor time form."""
import numpy as np

from . import selection_modes as sm
from .circulation_moving import dot
from .gap_metric import require


def frame(mode):
    """Orthonormal component convention T_rψ = -i a, T_φψ = b."""
    require(mode.m == 1, "first angular tensor")
    y = mode.a.y
    x, z = np.sqrt(y), np.sqrt(1-y)
    return x, z, (1-y)/2, z*(1-5*y)/2


def background(mode, state):
    """Signed columns and radial derivatives in the fixed invariant frame."""
    a = mode.a
    up, down = a.spin(state[-1])
    dr = (2*np.sqrt(a.y*(1-a.y)))[:, None]
    rows = (a.u@up, a.d@down)
    grad = (dr*(a.du@up), dr*(a.dd@down))
    yield 1, a.n, 0, rows, grad
    yield -1, 0, a.n, sm.vacancy(rows), tuple(-v for v in sm.vacancy(grad))


def matter(mode, state):
    """Move derivatives onto the background by integration against the TT test."""
    x, z, a, b = frame(mode)
    w = mode.a.w
    p = mode.a.fields(state[-1])[1]
    result = []
    for i, (weight, r, s, rows, grad) in enumerate(background(mode, state)):
        def mechanical(angle, radius, potential):
            return tuple(((angle+k)/radius-radius*potential)[:, None]*v
                         for k, v in enumerate(rows))
        phi = mechanical(r, x, p)
        psi = mechanical(s, z, p[::-1])
        for j, side in enumerate((1, -1)):
            sector, vec = mode.sectors[2*i+j]
            for col in vec.T:
                pert = sector.rows(col)
                _, radial, first, _ = sm.products(x, z, psi, pert)
                dr_second = sm.products(x, z, grad, pert)[3]
                second = sm.products(x, z, phi, pert)[3]
                value = side*a*(radial+dr_second)-b*(first+second)
                result.append(.5*weight*(w@value))
    return np.array(result)


def maxwell(mode, state):
    """Direct magnetic and electric field terms plus the explicit covariant current."""
    x, z, a, b = frame(mode)
    w, lam = mode.a.w, mode.a.lam
    fields = state[0]
    n = len(mode.L)
    f, df = sm.toroidal(mode.a.y, mode.m, n)
    om = mode.omega[:n]
    tor = z[:, None]*f
    pr = tor/x[:, None]/om
    ph = -2*x[:, None]*((1-mode.a.y[:, None])*df-f)/om
    j1, j2 = x*fields["current1"], z*fields["current2"]
    # Curl interchanges toroidal and poloidal modes. The poloidal radial part is i*pr.
    mag = np.r_[om*((b*fields["b2"]*w)@ph-(a*fields["b2"]*w)@pr),
                om*((b*fields["b1"]*w)@tor)]/lam
    current = .5*np.r_[(b*j1*w)@tor, (b*j2*w)@ph-(a*j2*w)@pr]
    # The longitudinal electric field has no second-angle component at this harmonic.
    electric = np.r_[-(a*w*fields["electric"])@tor/lam, np.zeros(n)]
    return mag, current, electric


def vertex(mode, state):
    """Coefficient of q* for physical (charged sidebands, transverse A, P=i dot A)."""
    mag, current, electric = maxwell(mode, state)
    return np.r_[matter(mode, state), mag+current, electric]


def static(mode, state, number):
    """Lapse, scale and diagonal shear entries in the Hamiltonian for exp(qT+cc)."""
    _, _, a, b = frame(mode)
    y, w, lam = mode.a.y, mode.a.w, mode.a.lam
    d = np.array([a*a, b*b, a*a+b*b])
    s = state[0]
    stress = np.array([s["pressure"], s["p11"], s["p22"]])
    em = np.array([s["electric"], s["b1"], s["b2"]])**2/lam
    charged = stress-s["field"]+em
    # exp(-h/2) in the triad, exp(h) on the canonical electric and magnetic densities.
    diagonal = np.sum(d*(charged/4+em/2), axis=0)
    harmonics = sm.radial(y, 1, 0, number+1)[0]
    lapse = -(w*b*s["p12"])@harmonics
    return lapse, np.zeros(number), float(w@diagonal)


def spin(mode, state):
    """Signed Pauli density, distinct from the current that also acts on the mass index."""
    x, z, _, _ = frame(mode)
    first, second = np.zeros_like(x), np.zeros_like(z)
    for weight, _, _, (u, d), _ in background(mode, state):
        longitudinal, mix = dot(u, u)-dot(d, d), 2*dot(u, d)
        first += weight*(x*longitudinal-z*mix)
        second += weight*(z*longitudinal+x*mix)
    return first, second


def gyroscopic(mode, state):
    """Shear entry in the signed time form from the normal spin rotation."""
    _, _, a, b = frame(mode)
    return float(mode.a.w@(a*b*spin(mode, state)[1]))/4


def shift(mode, state, count):
    """Mixed shear and shift derivative of the Hamiltonian, toroidal then poloidal."""
    require(count >= 0, "nonnegative shift count")
    if count == 0:
        return np.empty(0)
    x, z, a, b = frame(mode)
    j1, j2 = spin(mode, state)
    f, df = sm.toroidal(mode.a.y, mode.m, count)
    om = 3+2*np.arange(count)
    tor = z[:, None]*f
    pr = tor/x[:, None]/om
    ph = -2*x[:, None]*((1-mode.a.y[:, None])*df-f)/om
    # Components of the symmetrized derivative without the half factor.
    e12 = tor/x[:, None]  # i times this
    er2 = (2*x*z*z)[:, None]*df
    # Use vanishing poloidal divergence and its known curl to avoid second derivatives.
    err_minus_e22 = 2*((2*x/z-z/x)[:, None]*pr-ph/x[:, None])  # i times this
    er1 = tor*om-2*((z/x)[:, None]*ph+pr/x[:, None])
    w = mode.a.w/8
    return np.r_[-(w*a*j2)@e12-(w*b*j2)@er2, (w*b*j1)@er1-(w*a*j1)@err_minus_e22]
