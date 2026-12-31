"""Eliminate the angular shift on the projected cap branch before perturbing it."""
import numpy as np
from scipy.special import roots_legendre
from scipy.optimize import root

from . import axial_tensor as tensor, mixed_induction as mi, return_contact as rc
from .gap_metric import require

Z = rc.ZETA
ROT = np.stack([np.cross(k, np.eye(3)).T for k in np.eye(3)])


def cross_table(x):
    return np.einsum("...a,aij->...ij", x, ROT)


def tail_matrix(nodes, order):
    """Integral from x to the adjacent pole with weight Lambda cos x."""
    n = len(nodes)
    b = np.pi/2
    # Barycentric interpolation of the regular factor on the even solution's nodes.
    t, w = roots_legendre(n)
    require(np.max(abs(nodes-(t+1)*b/2)) < 1.e-14, "Legendre rule")
    bary = (-1.)**np.arange(n)*np.sqrt((1-t*t)*w)
    u, weights = roots_legendre(order)
    result = np.empty((n, n))
    for i, x in enumerate(nodes):
        r = (b-x)*(1-u)*.5
        distance = (b-r)[:, None]-nodes
        same = abs(distance) < 1.e-15
        raw = bary/np.where(same, 1., distance)
        raw[same.any(axis=1)] = same[same.any(axis=1)]
        tail = (2*r-np.sin(2*r))/np.pi
        weight = np.sin(r)*tail*(2-tail)
        result[i] = ((weights*weight)*(b-x)/2)@(raw/raw.sum(axis=1)[:, None])
    return result


def constraint(c, r, order=128):
    b = np.pi/2-c.x
    s = np.sin(b)
    tail = (2*b-np.sin(2*b))/np.pi
    p = s*tail*(2-tail)
    integral = tail_matrix(c.x, order)
    # sqrt of twice the completed energy, operating on L/(Lambda s).
    metric = 8*c.weight/(Z*tensor.inertia(r*Z)*p**2*s**4)
    return np.sqrt(metric)[:, None]*integral


def spin_weight(c):
    tail = (np.pi-2*c.x-np.sin(2*c.x))/np.pi
    return 15/(2*np.pi)*tail*(2-tail)*np.cos(c.x)


def momentum(c, pose):
    q, y, v, z, w, *_ = rc.unpack(pose)
    value = spin_weight(c)[:, None]*mi.expect(q, mi.S)/2
    for pos, vel in ((y, v), (z, w)):
        value += np.cross(c.basis.T@pos, c.basis.T@vel)
    return value


def velocity(c, op, pose):
    return (op.T@(op@momentum(c, pose)))/c.weight[:, None]


def extra(c, op, pose):
    return .5*np.sum((op@momentum(c, pose))**2)


def projection(basis, weights, matrices):
    return np.einsum("ti,tj,tab->iajb", weights[:, None]*basis, basis,
                     matrices, optimize=True).reshape(basis.shape[1]*matrices.shape[-1], -1)


def solve_at(c, pose, omega, angular):
    """Co-rotating branch with specified shift, including both neutral directions."""
    state, y, _, z, _, scalar, _ = rc.unpack(pose)
    shift = projection(c.basis.T, c.weight, cross_table(angular))
    spin = (c.weight*spin_weight(c))@angular
    eye = np.eye(3)
    response = np.hstack([np.kron(g[:, None], eye) for g in [c.g, c.h]])
    # The zero of the angular shift is at the median.
    rgen = np.kron(np.eye(len(c.d)), mi.TURN)
    mass = np.diag(np.repeat(c.d, 3))
    old = c.g@y
    prior = c.h@z

    def equations(guess, output=False):
        ax, az, bx, bz, ell, scale, freq = guess
        a, b = np.array([ax, 0., az]), np.array([bx, 0., bz])
        rho = scale/rc.SCALE
        ham = rc.hamiltonian(c, ell, rho, a, b)+np.einsum(
            'a,aij->ij', spin-[0., 0., freq], mi.S)/2
        _, eigen = np.linalg.eigh(ham)
        q = (eigen*[-1., 0., 0., 1.])@eigen.conj().T
        j, jn = -mi.expect(q, mi.Q), mi.expect(q, rc.NEUTRAL)
        turn = freq*rgen-shift
        green = np.linalg.solve(mass+turn@turn, response)
        fields = green[:, :3]@j
        neutral = green[:, 3:]
        source = np.linalg.solve(eye+c.inertia*(1+rho)**2/4*(response[:, 3:].T@neutral), jn)
        other = neutral@source
        vel, speed = turn@fields, turn@other
        args = [t.reshape(-1, 3) for t in (fields, vel, other, speed)]
        trial = rc.pack(q, *args, scale, 0.)
        if output:
            return trial, freq
        return np.r_[(a-c.g@args[0])[[0, 2]], 1.e6*(b-c.h@args[2])[[0, 2]],
                     ell-mi.expect(q, mi.T)/2,
                     rc.acceleration(c, q, ell, rho, b)*rc.SCALE/(2*c.stiffness),
                     rc.budget(c, trial)[1][2]]

    start = np.r_[old[[0, 2]], prior[[0, 2]], mi.expect(state, mi.T)/2, scalar, omega]
    fit = root(equations, start, tol=5.e-13)
    require(np.linalg.norm(equations(fit.x)) < 5.e-10, "stationary projected response")
    return equations(fit.x, True)


def residual(c, pose, omega, angular):
    """Evaluate all the rotating equations with the completed angular constraint."""
    q, y, v, z, w, *_ = rc.unpack(pose)
    raw = rc.derivative(c, pose, omega)
    dq, *blocks = rc.unpack(raw)
    spin = (c.weight*spin_weight(c))@angular
    ham = np.einsum("a,aij->ij", spin, mi.S)/2
    dq -= 1j*(ham@q-q@ham)
    for deriv, value in zip(blocks[:4], (y, v, z, w)):
        deriv += (c.basis*c.weight)@np.cross(angular, c.basis.T@value)
    return np.linalg.norm(raw)


def settle(c, op, pose, omega):
    """Continue in the shift, enforcing the global angular constraint at each step."""
    previous = np.zeros((len(c.x), 3))
    for _ in range(24):
        angular = velocity(c, op, pose)
        err = np.sqrt(c.weight@((angular-previous)**2).sum(axis=1))
        if err < 5.e-13:
            break
        change = (c.weight*(c.basis[0]**2))@(angular[:, 2]-previous[:, 2])
        pose, omega = solve_at(c, pose, omega+change, angular)
        previous = angular
    require(err < 5.e-13, "angular constraint convergence")
    require(residual(c, pose, omega, angular) < 1.e-8 and
            np.linalg.norm(rc.budget(c, pose)[1]) < 1.e-9, "full rotating residual")
    return pose, omega, angular


def launch_floor(c, r, pose):
    """Dual lower bound even allowing a redistribution of both velocity fields."""
    t, s = np.sin(c.x), np.cos(c.x)
    test = t*t
    _, y, _, z, *_ = rc.unpack(pose)
    density = c.weight*sum((c.basis.T@a[:, 0])**2 for a in (y, z))
    mean = (density@test)/density.sum()
    variance = density@((test-mean)**2)
    gradient = Z*tensor.inertia(r*Z)/16*(c.weight@(s**4*np.sin(2*c.x)**2))
    imbalance = (c.weight*test)@momentum(c, pose)[:, 2]
    return np.array([imbalance, gradient, variance, imbalance**2/(4*gradient+2*variance)])


def quadratic(model, op, angular):
    """Shift contribution to the odd Hessian. The local second-order generator matters."""
    c = model.c
    n, size = len(model.wave), len(model.G)
    changes = np.zeros((len(c.x), 3, 2*size))
    turn = projection(model.E, c.weight, cross_table(angular))
    hturn = np.einsum("tijk,ljk->til", cross_table(angular)[:, None]@model.axes
                      -model.axes@cross_table(angular)[:, None], model.axes)
    # hturn currently has input before output.
    shift = projection(model.F, c.weight*np.cos(c.x)**2, hturn.swapaxes(1, 2))
    # F includes 1/sqrt(I Z). Use its inverse Gram normalization.
    scale = (model.F[:, 0]**2)@(c.weight*np.cos(c.x)**2)
    coupled = np.zeros_like(model.G)
    coupled[6*n:, 6*n:] = shift/scale
    for k, (u, v, _, _) in enumerate(model.fields):
        j = k*3*n
        coupled[j:j+3*n, j:j+3*n] = turn
        for first, field in [(j, -v), (size+j, u)]:
            changes[:, :, first:first+3*n] = (
                cross_table(field)[:, :, None, :]*model.E[:, None, :, None]).reshape(len(c.x), 3, -1)
    # The positive term is the energy of the first-order change in angular flow.
    root = (op@changes.reshape(len(c.x), -1)).reshape(-1, 2*size)
    hess = root.T@root
    hess[size:, :size] += coupled
    hess[:size, size:] += coupled.T
    return hess


def complete(model, op, angular):
    from dataclasses import replace
    hess = quadratic(model, op, angular)
    k = model.K+hess
    a = np.vstack((k[len(model.G):], -k[:len(model.G)]))
    return replace(model, H=model.H+hess, K=k, A=a)
