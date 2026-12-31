"""Exchange checks for the opposite first angular sector on the smooth paired state."""
import numpy as np

from . import selection_modes as sm
from .gap_metric import require


def transformation(sector):
    """Exchange the Jacobi weights, the two mass indices and the lower-row sign."""
    i, j = sector.size, sector.m-sector.size
    row = np.r_[(-1.)**np.arange(i), -(-1.)**np.arange(j)]
    return np.kron([[0., -1.], [1., 0.]], np.diag(row))


def compare(mode, state):
    """Build the other angular sectors and reproject their density and transverse current."""
    a = mode.a
    potential, mag = a.fields(state[-1])[:2]
    scale = 1+a.lam/3*state[1][0]
    child = sm.rows(a, state[-1])
    bgs = child, sm.vacancy(child)
    x, z = np.sqrt(a.y), np.sqrt(1-a.y)
    project = sm.projection(a, 1, len(mode.L))[0]
    charges, current = [], []
    err = 0.
    for t, (first, vecs) in enumerate(mode.sectors):
        r, s, sign = (a.n, 0, 1) if t < 2 else (0, a.n, -1)
        side = (-1)**t
        second = sm.Sector(a, s, r+side, first.size, potential, mag, scale)
        u = transformation(first)
        err = max(err, np.max(abs(second.operator@u+u@first.operator)))
        bg = sm.vacancy(bgs[t//2])
        for col in (u@vecs).T:
            per = second.rows(col)
            pair = (bg, per) if side == 1 else (per, bg)
            rho, radial, j1, j2 = sm.products(x, z, *pair)
            g, b = project((rho[::-1], -radial[::-1], j2[::-1], j1[::-1]))
            charges.append(-sign*g)
            current.append(-sign*b)
    out = dict(hamiltonian=err, density=np.max(abs(mode.R+np.array(charges).T)),
               current=np.max(abs(mode.B-np.array(current).T)))
    require(max(out.values()) < 1.e-8, "independent second-axis matter and field transformation")
    return out


def parity(d):
    """Basis signs after swapping the occupied and missing sectors and the flight labels."""
    sign = np.ones(len(d.g))
    sign[d.n+d.k:d.c] = -1.       # transverse electric momentum
    sign[d.s+d.d:d.r] = -1.       # conjugate metric speeds
    sign[d.r+d.m:] = -1.         # transverse shift
    return sign


def joint(parent, solution, derivative, observable, frequency, pole):
    """An equal-norm release in quadrature on both axes. Return unit-norm joint diagnostics."""
    d = parent.d
    sign = parity(d)
    # In the exchanged basis, the opposite pencil is (D H D, -D G D).
    # Each axis is an orthogonal Fourier component at linear order.
    one = solution/np.sqrt(2.)
    two = 1j*sign[:, None]*one.conj()
    dz = -1j*sign[:, None]*derivative.conj()/np.sqrt(2.)
    charge = np.column_stack((observable@one, (observable*sign)@two))
    size = np.linalg.norm(charge, axis=1)
    # Evaluate both equations at multiple phases without constructing a doubled matrix.
    other = sign[:, None]*two
    residual = parent.d.h@other+parent.d.g@(sign[:, None]*dz)
    ang = parent.angular(one)
    opposite = -parent.angular(other)
    exchange = np.max(abs(ang+opposite))
    err = dict(equation=np.max(abs(residual)), rotation=exchange,
               orthogonal=np.max(abs(size-abs(observable@solution))))
    return dict(positive_angular_number=1, phi_frequency=frequency, psi_frequency=-frequency,
                first_coefficients=[[v.real, v.imag] for v in [pole/np.sqrt(2.), 1j*pole.conjugate()/np.sqrt(2.)]],
                phase_convention="equal norm, quarter turn in longitude at release",
                angular_change_phi=ang[:, -1]-ang[:, 0], angular_change_psi=opposite[:, -1]-opposite[:, 0],
                end_circles=[[v.real, v.imag] for v in charge[-1]], joint_end=size[-1], errors=err)
