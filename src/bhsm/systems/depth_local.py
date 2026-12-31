"""Local vectorlike charged transport on two fixed reciprocal caps.

Conditional test, not an attachment of the chiral theory to the bulk.
Time t/R and energy RH, both hemispheres included with measure d rho/2.
"""
from dataclasses import dataclass

import numpy as np
from scipy.linalg import eigh, block_diag
from scipy.special import roots_legendre, eval_jacobi

from .gap_metric import require
from .return_radial import CAP, ZETA

TURN = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 0.]])
SIGMA = np.array([[[0., 1.], [1., 0.]], [[0., -1j], [1j, 0.]], np.diag([1., -1.])])


def angular():
    """j=2, both signs of D3. Average over the spectator index."""
    up = np.diag(np.sqrt([4., 6., 6., 4.]), -1)
    j = np.array([(up+up.T)/2, (up-up.T)/(2j), np.diag(np.arange(-2, 3))])
    spin = np.array([np.kron(np.eye(5), s) for s in SIGMA])
    orbital = np.array([np.kron(x, np.eye(2)) for x in j])
    total = orbital+spin/2
    d3 = np.eye(10)*1.5+2*(spin@orbital).sum(axis=0)
    # Simultaneous real eigenvectors of D3 and F_z.
    _, u = eigh((d3+total[2]/8).real)
    lam = np.round(np.diag(u.T@d3@u).real, 10)
    magnetic = np.round(np.diag(u.T@total[2]@u).real, 10)
    gap = 3*spin[2]@orbital[2]-(spin@orbital).sum(axis=0)
    return lam, magnetic, u.T@spin@u, u.T@total@u, (u.T@gap@u).real


def fermions(t, w, lam, count):
    """Two half-density bases divided by sqrt(sin rho), and the radial Dirac block."""
    s = np.sqrt(1-t*t)
    tables = []
    for value in lam:
        l = abs(value)
        a, b = l-.5, l+.5
        f = np.array([eval_jacobi(k, a, b, t) for k in range(count)]).T
        f *= (s**a*np.sqrt(1+t))[:, None]
        f /= np.sqrt(w@(f*f))
        h = f[::-1]*(-1.)**np.arange(count)
        tables.append([f, h] if value > 0 else [h, -f])
    return np.array(tables).transpose(1, 0, 2, 3), abs(lam[:, None])+.5+np.arange(count)


def electric(t, w, count):
    """Flux integral from the north pole. Drop the constant charge mode on the neutral leaf."""
    s2 = 1-t*t
    k = np.arange(1, 2*count+3)
    poly = np.array([eval_jacobi(i, 4., 4., t) for i in k])
    anti = np.array([s2**5*eval_jacobi(i-1, 5., 5., t)/(2*i) for i in k])
    norm = (poly**2)@(w*s2**4)
    return (anti.T/norm)@(poly*w)


def modes(t, w, weight, count):
    """All parities of the cap Maxwell form, no boundary radiation term."""
    s = np.sqrt(1-t*t)
    poly = np.array([eval_jacobi(i, 2.5, 2.5, t) for i in range(count)])
    grad = t*poly
    for i in range(1, count):
        grad[i] -= s*s*(i+6)/2*eval_jacobi(i-1, 3.5, 3.5, t)
    u = s*poly
    wt = weight*w
    d, tr = eigh((grad*wt)@grad.T+4*(poly*wt)@poly.T, (u*wt)@u.T)
    tr[:, 0] *= np.sign(tr[0, 0])
    return d, u.T@tr, grad.T@tr


@dataclass
class Grid:
    t: np.ndarray
    w: np.ndarray
    s: np.ndarray
    weight: np.ndarray
    norm: float
    mu: float
    lam: np.ndarray
    mag: np.ndarray
    spin: np.ndarray
    total: np.ndarray
    gap: np.ndarray
    basis: np.ndarray
    level: np.ndarray
    primitive: np.ndarray
    poisson: np.ndarray
    eig: np.ndarray
    field: np.ndarray
    slope: np.ndarray


def grid(r, mr, count=8, waves=16, order=80):
    require(count >= 2 and waves >= 2 and 2*count+6 < order and 2*waves < order, "spatial quadrature")
    t, w = roots_legendre(order)
    w = w/2
    s = np.sqrt(1-t*t)
    tail = 2*(np.arccos(abs(t))-s*abs(t))/np.pi
    weight = tail*(2-tail)
    lam, mag, spin, total, gap = angular()
    basis, level = fermions(t, w, lam, count)
    d, field, slope = modes(t, w, weight, waves)
    prim = electric(t, w, count)
    norm = CAP*r*ZETA
    poisson = (prim.T/w[:, None])@((w/(weight*s**4*norm))[:, None]*prim)
    return Grid(t, w, s, weight, norm, mr*ZETA, lam, mag, spin, total,
                gap, basis, level, prim, poisson, d, field, slope)


def reconstruct(c, psi):
    return c.basis@psi


def densities(c, u, occ):
    """Physical electron signs. The matrices use the mass-diagonal convention."""
    charge = -np.einsum("aitl,aitl,l->t", u.conj(), u, occ).real
    j = -2*np.einsum("itl,kij,jtl,l->tk", u[0].conj(), c.spin, u[1], occ).real
    flux = 2*c.s*np.einsum("itl,itl,l->t", u[0].conj(), u[1], occ).imag
    return charge, j, flux


def field_force(c, j):
    return c.field.T@((c.w/c.s/np.sqrt(c.norm))[:, None]*j)


def vector(c, y):
    return c.field@y/np.sqrt(c.norm)


def matrix(c, phi, y, omega):
    require(np.max(abs(y[:, 1])) < 1.e-13, "real stationary xz plane only")
    n = c.level.size
    a = vector(c, y)
    scalar = (c.basis.transpose(0, 1, 3, 2)*(c.w*phi))@c.basis
    v = np.einsum("tk,kij->ijt", a*(c.w/c.s)[:, None], c.spin).real
    off = (c.basis[0, :, None].swapaxes(-1, -2)*v[:, :, None, :])@c.basis[1, None]
    off = off.transpose(0, 2, 1, 3).reshape(n, n)+np.diag(c.level.ravel())
    rot = np.diag(np.repeat(c.mag, c.level.shape[1]))*omega
    upper = c.mu*np.eye(n)-rot-block_diag(*scalar[0])
    lower = -c.mu*np.eye(n)-rot-block_diag(*scalar[1])
    return np.block([[upper, off], [off.T, lower]])


def starting(c):
    """Two positive and two negative free legs selected before any rotation."""
    psi = np.zeros((2, *c.level.shape, 4))
    for i, mz in enumerate([-.5, -1.5, .5, 1.5]):
        idx, = np.flatnonzero((c.lam == 5.5) & (c.mag == mz))
        e = np.hypot(c.mu, c.level[idx, 0])
        a, b = np.sqrt((1+c.mu/e)/2), np.sqrt((1-c.mu/e)/2)
        psi[:, idx, 0, i] = (a, b) if i < 2 else (-b, a)
    return psi


def weights(f):
    return np.array([1-f, f, f-1, -f])


def load_gap(c, psi, occ, y):
    u = reconstruct(c, psi)
    orbital = 2*np.einsum("itl,ij,jtl,l->t", u[0].conj(), c.gap, u[1], occ).real
    b = 2*(c.field@y)/c.s[:, None]
    magnetic = (c.w*c.weight)@(b[:, 0]**2+b[:, 1]**2-2*b[:, 2]**2)
    return (c.w/c.s)@orbital, magnetic


def rotate(c, f):
    """Stationary source, angular generator and both radial Maxwell equations."""
    seed = starting(c)
    ref = seed.reshape(-1, 4)
    occ = weights(f)
    omega = np.sqrt(c.eig[0])
    phi = c.t*0.
    y = np.zeros((len(c.eig), 3))
    y[0, 0] = np.sqrt((1+2*f)/omega)
    for step in range(50):
        h = matrix(c, phi, y, omega)
        _, cols = eigh(h)
        ov = ref.T@cols
        choose = np.argmax(abs(ov), axis=1)
        lookup = ov[np.arange(4), choose]
        require(min(abs(lookup)) > .75, "loss of occupied branch")
        psi = (cols[:, choose]*np.sign(lookup)).reshape(seed.shape)
        q, j, _ = densities(c, reconstruct(c, psi), occ)
        force = field_force(c, j)
        mag = np.einsum("ainl,i,l->", psi**2, c.mag, occ)
        trial = np.zeros_like(force)
        trial[:, 2] = force[:, 2]/c.eig
        trial[1:, 0] = force[1:, 0]/(c.eig[1:]-omega**2)
        trial[0, 0] = np.sqrt(-mag/omega-trial[1:, 0]@trial[1:, 0])
        new = np.sqrt(c.eig[0]-force[0, 0]/trial[0, 0])
        pot = c.poisson@q
        error = max(abs(new-omega), np.linalg.norm(y-trial), np.linalg.norm(phi-pot))
        if error < 5.e-13:
            break
        omega, y, phi = new, trial, pot
    require(error < 5.e-13, "rotating branch convergence")
    v = y@(omega*TURN.T)
    return psi, y, v, omega, occ


def balance(c):
    """Seek mean axial stress balance, leaving the occupation as an explicit input."""
    from scipy.optimize import brentq

    def stress(f):
        psi, y, _, _, occ = rotate(c, f)
        return sum(load_gap(c, psi, occ, y))

    start, end = stress(0.), stress(1.)
    require(start < 0 < end, "pressure bracket")
    f = brentq(stress, 0., 1., xtol=2.e-12)
    return rotate(c, f)


def at_points(c, u, a, potential):
    """Multiplication by X sigma.A/c - potential before radial projection."""
    up = u[::-1].reshape(2, 10, -1)
    out = -u.astype(complex, copy=False)*potential[None, None, :, None]
    for p, mat in enumerate(c.spin):
        out += (mat@up).reshape(u.shape)*(a[:, p]/c.s)[None, None, :, None]
    return out


def radial_action(c, psi):
    return np.stack([c.mu*psi[0]+c.level[:, :, None]*psi[1],
                     c.level[:, :, None]*psi[0]-c.mu*psi[1]])


def action(c, psi, u, y, q):
    part = at_points(c, u, vector(c, y), c.poisson@q)
    return radial_action(c, psi)+c.basis.swapaxes(-1, -2)@(c.w[:, None]*part)


def charge_and_current(c, u, occ):
    q = -((abs(u)**2).sum(axis=(0, 1))@occ)
    bra = u[0].conj().reshape(10, -1)
    ket = u[1].reshape(10, -1)
    j = -2*np.array([((bra*(mat@ket)).real.sum(axis=0).reshape(-1, 4)@occ)
                     for mat in c.spin]).T
    return q, j


def pack(psi, y, v):
    return np.concatenate([psi.ravel(), y.ravel(), v.ravel()]).astype(complex, copy=False)


def unpack(c, data):
    n = len(c.eig)*3
    return (data[:-2*n].reshape(2, *c.level.shape, 4),
            data[-2*n:-n].real.reshape(-1, 3), data[-n:].real.reshape(-1, 3))


def rhs(c, orbit):
    psi0, y0, _, omega, occ = orbit
    u = reconstruct(c, psi0)
    charge, _ = charge_and_current(c, u, occ)
    rot = omega*c.mag[None, :, None, None]
    h = action(c, psi0, u, y0, charge)-rot*psi0
    freq = (psi0*h).sum(axis=(0, 1, 2))
    turn = omega*TURN.T

    def evolution(_, data):
        psi, y, v = unpack(c, data)
        u = reconstruct(c, psi)
        q, j = charge_and_current(c, u, occ)
        spinor = action(c, psi, u, y, q)-(rot+freq)*psi
        accel = field_force(c, j)-c.eig[:, None]*y
        return pack(-1j*spinor, v-y@turn, accel-v@turn)
    return evolution


def budget(c, psi, y, v, occ):
    u = reconstruct(c, psi)
    q, j = charge_and_current(c, u, occ)
    kinetic = ((psi.conj()*radial_action(c, psi)).real.sum(axis=(0, 1, 2)))@occ
    matter = kinetic-np.sum(field_force(c, j)*y)
    coulomb = .5*(q*c.w)@(c.poisson@q)
    field = .5*np.sum(v*v+c.eig[:, None]*y*y)
    spin = np.einsum("ainl,kij,ajnl,l->k", psi.conj(), c.total, psi, occ).real
    return np.array([matter, coulomb, field]), spin+np.cross(y, v).sum(axis=0)


def shift(c, psi, theta):
    """Unitary 0-to-1 normal displacement with opposite sign in the free ± energy spaces."""
    result = psi.copy()
    for i in range(10):
        energy = np.hypot(c.level[i, :2], c.mu)
        a, b = np.sqrt((1+c.mu/energy)/2), np.sqrt((1-c.mu/energy)/2)
        frames = np.array([[a, -b], [b, a]]).transpose(2, 0, 1)
        free = frames.swapaxes(1, 2)@psi[:, i, :2].transpose(1, 0, 2)
        flip = np.array([[-1., 1.], [1., -1.]])
        moved = np.cos(theta)*free+np.sin(theta)*flip[:, :, None]*free[::-1]
        result[:, i, :2] = (frames@moved).transpose(1, 0, 2)
    return result


def launch(c, orbit, excess, sign, pulse=False):
    from scipy.optimize import brentq

    psi, y, v, omega, occ = orbit
    if pulse:
        kernel = (c.field.T*(c.w*c.weight*c.s**32))@c.field
        kick = kernel@y
        return pack(psi, y, v+sign*np.sqrt(2*excess)*kick/np.linalg.norm(kick)), None
    base = budget(c, psi, y, v, occ)[0].sum()

    def cost(angle):
        pos = shift(c, psi, sign*angle)
        return budget(c, pos, y, v, occ)[0].sum()-base-excess
    theta = sign*brentq(cost, 0., .05, xtol=1.e-13)
    return pack(shift(c, psi, theta), y, v), theta


def follow(c, orbit, start, steps=256, stop=2*np.pi, tol=2.e-9):
    from scipy.integrate import solve_ivp

    times = np.linspace(0, stop, steps+1)
    sol = solve_ivp(rhs(c, orbit), (0., stop), start, method="DOP853", t_eval=times,
                    rtol=tol, atol=tol/1000)
    require(sol.success, "depth transport")
    return times, sol.y.T.copy()
