"""The transverse shift pairs with the same signed momentum that perturbs gravity."""
import numpy as np

from . import selection_modes as sm
from .gap_metric import require


def harmonics(y, m, count):
    """Real coefficients of (i radial, phase one, phase two), toroidal then poloidal."""
    x, z = np.sqrt(y)[:, None], np.sqrt(1-y)[:, None]
    f, df = sm.toroidal(y, m, count)
    w = m+2+2*np.arange(count)
    zero = np.zeros_like(f)
    radial = np.column_stack((zero, m*z*f/(x*w)))
    first = np.column_stack((zero, -2*x*(z*z*df-f)/w))
    second = np.column_stack((z*f, zero))
    return radial, first, second


def matter(mode, state, count):
    """Mechanical derivative plus curl of the spin density, at fixed canonical spinor."""
    a, c = mode.a, state[-1]
    x, z = np.sqrt(a.y), np.sqrt(1-a.y)
    _, p, _, _ = a.fields(c)
    grid = harmonics(a.y, mode.m, count)
    test = [(a.w[:, None]*v).T for v in grid]
    omega = np.tile(mode.m+2+2*np.arange(count), 2)
    child = sm.rows(a, c)
    u, d = a.spin(c)
    derivative = a.du@u, a.dd@d
    vacancy = sm.vacancy(child)
    reflected = tuple(-v for v in sm.vacancy(derivative))
    columns = []
    for index, (sector, vecs) in enumerate(mode.sectors):
        side = (-1)**index
        if index < 2:
            bg, grad, r, s, sign = child, derivative, a.n, 0, 1
        else:
            bg, grad, r, s, sign = vacancy, reflected, 0, a.n, -1
        for col in vecs.T:
            v, w = sector.rows(col)
            upper = sm.dot(bg[0], v)
            lower = sm.dot(bg[1], w)
            spin_z = upper-lower
            spin_x = sm.dot(bg[0], w)+sm.dot(bg[1], v)
            spin = [side*(sm.dot(bg[1], v)-sm.dot(bg[0], w)),
                    x*spin_z-z*spin_x, z*spin_z+x*spin_x]
            # Integrate by parts so the derivative always hits the smooth background.
            rho = upper+lower
            orbital = [side*2*x*z*(sm.dot(grad[0], v)+sm.dot(grad[1], w)),
                       (r*rho+lower)/x-x*p*rho, (s*rho+lower)/z-z*p[::-1]*rho]
            spin_projected = sum(h@v for h, v in zip(test, spin, strict=True))
            canonical = sum(h@v for h, v in zip(test, orbital, strict=True))
            curl = omega*np.roll(spin_projected, count)
            columns.append(sign*(canonical+.5*spin_projected+.25*curl))
    return np.stack(columns)


def field(mode, state, count):
    """Total momentum from the electric and magnetic changes and the mechanical -rho dA."""
    a, m, f = mode.a, mode.m, state[0]
    x, z = np.sqrt(a.y), np.sqrt(1-a.y)
    br, b1, b2 = [a.w[:, None]*v for v in harmonics(a.y, m, count)]
    ar, a1, a2 = harmonics(a.y, m, len(mode.L))
    g, dg = sm.radial(a.y, m, 0, len(mode.L))
    # E_r contributes to phases one and two. The other two components contribute to r.
    er = -f["b2"][:, None]*b1+f["b1"][:, None]*b2
    e1, e2 = f["b2"][:, None]*br, -f["b1"][:, None]*br
    # Longitudinal E is -grad(delta V). The factor lambda cancels that of the stress.
    gauss = (-dg.T@((2*x*z)[:, None]*er)-g.T@((m/x)[:, None]*e1))/mode.L[:, None]
    spinor = mode.R.T@gauss
    # In the transverse electric field i P, the radial component is real with a minus sign.
    displacement = (-ar.T@er+a1.T@e1+a2.T@e2)/a.lam
    # Curl interchanges the two polarizations. The background electric field is radial.
    wave = a1.T@(f["electric"][:, None]*b2)-a2.T@(f["electric"][:, None]*b1)
    potential = np.roll(wave, len(mode.L), axis=0)*mode.omega[:, None]/a.lam
    potential -= sum(v.T@(f["charge"][:, None]*b)
                     for v, b in zip((ar, a1, a2), (br, b1, b2), strict=True))
    return spinor, potential, displacement


def vertex(mode, state, count):
    """Hamiltonian coefficient of -beta dot momentum, using the physical unscaled columns."""
    require(count >= 0 and mode.m == 1, "first angular shift sector")
    if count == 0:
        return np.empty((len(mode.D)+2*len(mode.omega), 0))
    gauss, potential, displacement = field(mode, state, count)
    return -np.vstack((matter(mode, state, count)+gauss, potential, displacement))


def profiles(a, state, gamma):
    """Phase variations with optical momentum divided by S^3 a gradient.

    Returns the two phase profiles, optical first angular momentum M and optical
    energy. The scale speed i times delta S dot at zero shift is gamma M/(2 S).
    """
    u, d = a.spin(state[-1])
    f, j1, j2, *_ = a.sources(state[-1])
    df = 2*(sm.dot(a.u@u, a.du@u)+sm.dot(a.d@d, a.dd@d))
    scale, gradient = 1+gamma*state[1][0], gamma*state[1][1]
    slope = (df-3*f*gradient/scale)/scale**3
    basis = sm.radial(a.y, 1, 0, 3)[0]
    h1, h2 = -slope[::-1, None]*basis, slope[:, None]*basis
    momentum = f[:, None]*h1-f[::-1, None]*h2
    energy = j1[:, None]*h1+j2[::-1, None]*h2
    return h1, h2, momentum, energy
