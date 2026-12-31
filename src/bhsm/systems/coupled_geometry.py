"""Kinetic, curvature and transverse momentum terms of the optical scalar and shear action."""
from types import SimpleNamespace

import numpy as np

from . import selection_modes as sm
from .gap_metric import require


def shifts(y, count):
    """Vector components and independent components of their metric Lie derivatives.

    Rows refer to the orthonormal frame in increasing y, phi, psi order.
    Imaginary factors are stripped from the radial vector component, the diagonal
    poloidal strains and the azimuthal toroidal strain.
    """
    x, b = np.sqrt(y)[:, None], np.sqrt(1-y)[:, None]
    if not count:
        return SimpleNamespace(**{k: np.empty((len(y), 0)) for k in ("rr","pp","ss","rp","rs","ps","pr","ph","tor")})
    f, df = sm.toroidal(y, 1, count)
    omega = 3+2*np.arange(count)
    tor = b*f
    pr = tor/(x*omega)
    ph = 2*x*(f-b*b*df)/omega
    # Use the Jacobi equation for the second derivative of x times P_k^(1,1).
    g = f/x
    dg = (df-f/(2*x*x))/x
    ddg = (-((2-4*x*x)*dg+((omega-3)*(omega+3)/4)*g))/(x*b)**2
    ddf = x*ddg+dg/x-g/(4*x**3)
    rr = 4*x*b*(b*df/x-f/(2*b*x**3))/omega
    pp = 2*(ph+b*pr)/x
    ss = -2*x*pr/b
    rp = 4*x*x*b*(2*df-b*b*ddf)/omega-pr/x
    rs = 2*x*b*b*df
    ps = tor/x
    return SimpleNamespace(tor=tor, pr=pr, ph=ph, rr=rr, pp=pp, ss=ss, rp=rp, rs=rs, ps=ps)


def geometry(parent, state, count):
    """Second variations in the exponential spatial metric at the saved equilibrium."""
    a = parent.mode.a
    y, w = a.y, a.w
    gamma = parent.gamma
    u, du, lap, _ = state[1]
    s, grad = 1+gamma*u, gamma*2*np.sqrt(y*(1-y))*du
    lap_w = 2*(s*gamma*lap+grad**2)
    t = (1-y)/2
    b = np.sqrt(1-y)*(1-5*y)/2
    norm = 2*(t*t+b*b)
    mass = (w@(s*s*norm))/(4*gamma)
    stiffness = w@((15*s*s+.5*lap_w)*norm-12*(grad*t)**2)/(4*gamma)
    j = parent.number
    profiles = sm.radial(y, 1, 0, j+1)[0]
    m = -6/gamma

    v = shifts(y, count)
    def gram(u, weight):
        return u.T@((w*weight)[:, None]*u)

    # For a transverse vector beta, the strain is L_beta g and tr L_beta g = 0.
    two = s*s/(4*gamma)
    shift_square = np.zeros((2*count, 2*count))
    shift_square[:count, :count] = 2*(gram(v.rs, two)+gram(v.ps, two))
    shift_square[count:, count:] = (gram(v.rr, two)+gram(v.pp, two)+gram(v.ss, two)
                                    +2*gram(v.rp, two)+m*gram(v.pr, grad**2))
    motion = np.zeros((j+2, 2*count))
    motion[:-1, count:] = profiles.T@((w*grad)[:, None]*v.pr)
    motion[-1, :count] = 2*(w*two)@(t[:, None]*v.rs+b[:, None]*v.ps)/mass
    # The mass-weighted projection implements the Legendre transform at fixed
    # conjugate momenta. Include only the retained speeds in the square completion.
    kin = np.r_[np.full(j, m), mass]
    cross = -kin[:, None]*motion[1:]
    beta = -shift_square-cross.T@motion[1:]
    require(mass > 0 and stiffness > 0, "nonzero tensor normalization")
    return SimpleNamespace(kin=kin, stiffness=stiffness, shift=beta, cross=cross,
                           motion=motion, norm=w@norm)


def basis(y, count):
    """Two transverse tensor families at angular number (1,0), norm squared 5/8.

    Frame order is increasing y, phi, psi. Suppress the common exp(i phi).
    Each even partner is the tensor curl of the odd member divided by 2*n+4.
    """
    from scipy.special import eval_jacobi

    y = np.asarray(y)[:, None]
    x, z = np.sqrt(y), np.sqrt(1-y)
    n = np.arange(count)
    omega = 2*n+4
    norm = .5*(omega**2-1)*(n+1)/(omega*(n+3))
    c = np.sqrt(.625/norm)
    poly = c*eval_jacobi(n, 2, 1, 2*y-1)
    dy = c*(n+4)*eval_jacobi(n-1, 3, 2, 2*y-1)
    dy[:, 0] = 0.
    # The Jacobi equation evaluates the derivatives in curl(T) without axis divisions.
    a = (1-y)*poly/2
    b = z*((1-5*y)*poly/2+y*(1-y)*dy)
    rr = x*(2*poly-(1-y)*dy)/omega
    rp = x*z*(-2*poly+(1-y)*dy)/omega
    pp = x*((6-10*y+2*(1-y)*n*(n+4))*poly+(1-y)*(1+y)*dy)/omega
    out = np.zeros((len(y), 2*count, 3, 3), complex)
    u, v = out[:, :count], out[:, count:]
    u[:, :, 0, 2] = u[:, :, 2, 0] = -1j*a
    u[:, :, 1, 2] = u[:, :, 2, 1] = b
    v[:, :, 0, 0], v[:, :, 1, 1], v[:, :, 2, 2] = rr, pp, -rr-pp
    v[:, :, 0, 1] = v[:, :, 1, 0] = 1j*rp
    return out


def bending(parent, state, ts):
    """Tensor mass and stiffness and mixed scalar terms, including spatial gradients of S."""
    a, gamma = parent.mode.a, parent.gamma
    y, w = a.y, a.w
    u, du, lap, _ = state[1]
    s = 1+gamma*u
    grad2 = 4*y*(1-y)*(gamma*du)**2
    lap_w = 2*(s*gamma*lap+grad2)
    nt = ts.shape[1]
    rates = np.tile(4+2*np.arange(nt//2), 2)**2-1
    inner = np.einsum("yijk,yljk->yil", ts.conj(), ts).real
    radial = np.einsum("yij,ylj->yil", ts[:, :, 0].conj(), ts[:, :, 0]).real
    norm = np.einsum("y,yij->ij", w, inner)
    require(np.max(abs(norm-.625*np.eye(nt))) < 1.e-10, "tensor normalization")
    mass = np.einsum("y,yij->ij", w*s*s/(4*gamma), inner)
    stiffness = .5*(rates[:, None]+rates)*mass
    stiffness += np.einsum("y,yij->ij", w*lap_w/(8*gamma), inner)
    stiffness -= np.einsum("y,yij->ij", w*3*grad2/gamma, radial)
    f = sm.radial(y, 1, 0, parent.number+1)[0]
    diag = np.column_stack((lap-2*(1-2*y)*du, 2*(1-y)*du, -2*y*du))
    contraction = np.einsum("yk,yikk->yi", diag, ts.real)
    us = -6*f.T@(w[:, None]*contraction)
    rr = ts[:, :, 0, 0].real*grad2[:, None]/gamma
    hs = f.T@(w[:, None]*(rr-2*s[:, None]*contraction))
    # The combined local Hamiltonian constraint reduces to -T:Hess(S^2)/(2 gamma).
    expected = -f.T@(w[:, None]*(rr+s[:, None]*contraction))
    return SimpleNamespace(mass=mass, stiffness=stiffness, us=us, hs=hs, expected=expected)
