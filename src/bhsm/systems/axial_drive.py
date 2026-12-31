"""Odd pressure and reversing fields on the saved even projected rotor.

Quadratic variational comparison. Clock proper time / r, energy rH.
The columns of E and F are orthonormal Maxwell and tensor depth modes.
"""
from dataclasses import dataclass

import numpy as np
from scipy.linalg import block_diag, eigh
from scipy.special import eval_jacobi

from . import axial_tensor as tensor, mixed_induction as mi, return_contact as rc
from .gap_metric import require

Z = rc.ZETA
TURN = mi.TURN


def shear_axes():
    x, y, z = np.eye(3)

    def pair(a, b):
        return np.outer(a, b)+np.outer(b, a)

    return np.stack([pair(x, z), pair(y, z), np.diag([1., -1., 0.]),
                     pair(x, y), np.diag([-1., -1., 2.])/np.sqrt(3)])/np.sqrt(2)


def generator(axes, turn):
    return np.einsum('aij,bij->ab', axes, turn@axes-axes@turn)


def odd(c, n):
    """Odd waves on the positive half x. Match the even cap quadrature exactly."""
    t, s = np.sin(c.x), np.cos(c.x)
    k = np.arange(n)*2+1
    poly = np.array([eval_jacobi(i, 2.5, 2.5, t) for i in k])
    basis = s*poly
    slope = np.array([s*s*(i+6)/2*eval_jacobi(i-1, 3.5, 3.5, t)
                      for i in k])-t*poly
    mass = (basis*c.weight)@basis.T
    stiffness = (slope*c.weight)@slope.T+4*(poly*c.weight)@poly.T
    d, v = eigh(stiffness, mass)
    v *= np.where(v[0] < 0., -1., 1.)
    return d/Z**2, basis.T@v, slope.T@v


def reconstruction(c, pose, r):
    q, y, v, z, w, rho, _ = rc.unpack(pose)
    current = -mi.expect(q, mi.Q)
    neutral = mi.expect(q, rc.NEUTRAL)-c.inertia*(1+rho/rc.SCALE)**2*(c.h@z)/4
    fields = []
    for pos, speed, scale, j in [(y, v, rc.radial.CAP, current), (z, w, 5*np.pi**2, neutral)]:
        denom = np.sqrt(scale*r)*Z
        fields.append((c.basis.T@pos, c.basis.T@speed, c.slope.T@pos, j/denom))
    return fields


@dataclass
class Model:
    c: rc.Caps
    omega: float
    wave: np.ndarray
    shear: np.ndarray
    E: np.ndarray
    Ex: np.ndarray
    F: np.ndarray
    axes: np.ndarray
    fields: list
    gyro: np.ndarray
    G: np.ndarray
    K: np.ndarray
    H: np.ndarray
    A: np.ndarray


def assemble(c, pose, omega, r, n=12, m=8, count=5, spin=True):
    """Second variation in canonical coordinates (u_Q,u_d,h,p_Q,p_d,p_h)."""
    t, s = np.sin(c.x), np.cos(c.x)
    lam = 1-((2*c.x+np.sin(2*c.x))/np.pi)**2
    wt = c.weight
    beta = wt*15*lam/(2*np.pi*Z)
    probability = beta*Z*s
    axes = shear_axes()[:count]
    d, E, Ex = odd(c, n)
    shear, modes, _ = tensor.modes(t, wt/lam, lam, 2*m)
    shear = shear[1::2]/Z**2
    F = modes[:, 1::2]/np.sqrt(Z*tensor.inertia(r*Z))
    q = rc.unpack(pose)[0]
    gen = generator(axes, TURN)
    G = block_diag(np.kron(np.eye(2*n), TURN), np.kron(np.eye(m), gen))
    gyro = np.zeros((count, count))
    if spin:
        for a, vec in enumerate(np.eye(3)):
            cross = np.cross(vec, np.eye(3)).T
            gyro += mi.expect(q, mi.S)[a]*generator(axes, cross)/8
    gyro = np.kron(F.T@(probability[:, None]*F), gyro)
    size = len(G)
    base = np.r_[np.repeat(np.tile(d, 2), 3), np.repeat(shear, count)]
    H = np.diag(np.r_[base, np.ones_like(base)])
    hh, pp = slice(6*n, size), slice(size+6*n, 2*size)
    H[pp, hh] = -gyro
    H[hh, hh] += gyro.T@gyro
    H[hh, pp] = -gyro.T
    # h -> X h in the abstract tensor coordinates. Spatial spin term is
    # (1/2)tr exp(2h) = 3/2 + tr h^2 + O(h^3).
    coeff = np.broadcast_to(mi.expect(q, mi.T)*beta[:, None, None]*np.eye(count),
                            (len(wt), count, count)).copy()
    fields = reconstruction(c, pose, r)
    for k, (u, v, ux, j) in enumerate(fields):
        amp, electric, radial = (a@axes.transpose(0, 2, 1) for a in [u, v, ux])
        read = axes@j
        curl = 4/(Z*s)**2
        # (h V)^2+(h U')^2/Z^2+4(h U)^2/(Zs)^2 - J.h^2 U/2.
        for a, weight in [(amp, wt*curl), (electric, wt), (radial, wt/Z**2)]:
            coeff += weight[:, None, None]*np.einsum('ati,bti->tab', a, a)
        mixed = np.einsum('ai,bti->tab', read, amp)
        coeff -= .25*beta[:, None, None]*(mixed+mixed.swapaxes(1, 2))
        pos = slice(3*n*k, 3*n*(k+1))
        vel = slice(size+3*n*k, size+3*n*(k+1))

        def integrate(a, b):
            return np.einsum('tp,tq,ati->piqa', a, F, b, optimize=True).reshape(3*n, -1)

        p = 2*integrate(E*wt[:, None], electric)
        x = (2*integrate(E*(wt*curl)[:, None], amp)
             -2*integrate(Ex*(wt/Z**2)[:, None], radial)
             +integrate(E*beta[:, None], np.broadcast_to(read[:, None, :], amp.shape)))
        H[pos, hh], H[hh, pos] = x, x.T
        H[vel, hh], H[hh, vel] = p, p.T
    H[hh, hh] += 2*np.einsum('ti,tj,tab->iajb', F, F, coeff, optimize=True).reshape(count*m, -1)
    K = H.copy()
    K[size:, :size] -= omega*G
    K[:size, size:] += omega*G
    A = np.vstack((K[size:], -K[:size]))
    return Model(c, omega, d, shear, E, Ex, F, axes, fields, gyro, G, K, H, A)

def indices(model):
    n, m = len(model.wave), len(model.shear)
    return n, m, len(model.G)


def axial_force(model, field):
    """The axial equation in rotating components is u''+du=-Xh+P h'."""
    n, _, size = indices(model)
    q = np.arange(2, 3*n, 3)+3*n*field
    return model.H[q, 6*n:size], model.H[q+size, 6*n:size]


def inverse(model, frequency, b):
    """Necessary mean bare shear energy for a specified harmonic axial projection."""
    n, _, size = indices(model)
    rotation = model.G[6*n:, 6*n:]
    freq = frequency*1j*np.eye(size-6*n)+model.omega*rotation
    metric = freq.conj().T@freq+np.diag(np.repeat(model.shear, len(model.axes)))
    result = []
    for k in range(2):
        x, p = axial_force(model, k)
        read = -x+1j*frequency*p
        drive = (model.wave-frequency**2)*b
        response = read@np.linalg.solve(metric, read.conj().T)
        floor = abs(drive[0])**2/(4*response[0, 0].real)
        result.append((drive[0], np.sqrt(response[0, 0].real), floor))
    return np.array(result)


def forms(model):
    """Free positive energies for the two wave fields and the tensor motion."""
    n, _, size = indices(model)
    # Include all three polarizations before selecting the axial one.
    eye = np.eye(2*size)
    q, p = eye[:size], eye[size:]
    h = q[6*n:]
    vel = p[6*n:]-model.gyro@h
    kinetic = np.vstack((vel, np.repeat(np.sqrt(model.shear), len(model.axes))[:, None]*h))
    forms = {"geometry": kinetic}
    for k, name in enumerate(("common", "neutral")):
        sl = slice(3*n*k, 3*n*(k+1))
        field = np.vstack((p[sl], np.repeat(np.sqrt(model.wave), 3)[:, None]*q[sl]))
        forms[name] = field
        forms[name+"_axial"] = field[2::3]
    return forms


def initials(model):
    """Unit speed inputs. Multiply by sqrt(2*budget) for the physical comparison."""
    n, _, size = indices(model)
    drive = np.eye(2*size)[size:]
    # Lowest transverse-axial tensor; the second input is a *planar* difference velocity.
    return dict(tilt=drive[6*n+1], difference=drive[3*n], planar=drive[0],
                axial=drive[2], diagonal=drive[6*n+2])


def propagate(model, steps=512):
    """Matrix exponential in rotating axes over two round trips."""
    from scipy.linalg import expm

    n, m, size = indices(model)
    initial = initials(model)
    times = np.linspace(0, 2*np.pi*Z, steps+1)
    step = expm(times[1]*model.A)
    states = np.empty((len(times), 2*size, len(initial)))
    states[0] = np.column_stack(tuple(initial.values()))
    for i in range(steps):
        states[i+1] = step@states[i]
    return times, {k: states[:, :, j] for j, k in enumerate(initial)}
