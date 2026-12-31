"""Weak variations of the gravitational action for angular Fourier harmonics.

Scale, lapse, shift and trace-free strain use the unit optical sphere as reference.
The result is minus the variation of the gravitational Lagrangian, in the same
unscaled coordinates as the Hamiltonian variations of matter and passing paths.
"""
from collections import Counter
from math import factorial, prod

import numpy as np


def _merge(a, b):
    """Add coefficient dictionaries without modifying shared arrays."""
    out = a.copy()
    for k, value in b.items():
        out[k] = value+out[k] if k in out else value
    return out


def _product(a, b, rule):
    """Convolve distinct wave indices. Repeated formal indices vanish."""
    out = {}
    for i, x in a.items():
        for j, y in b.items():
            if i & j:
                continue
            v = np.einsum(rule, x, y)
            k = i | j
            out[k] = out[k]+v if k in out else v
    return out


class _Series:
    """Multilinear Taylor coefficients and the chain rule for a scalar action."""
    def __init__(self, coeff, parents=()):
        self.c = coeff
        self.parents = parents
        self.grad = {}

    def __add__(self, other):
        return _Series(_merge(self.c, other.c), ((self, None), (other, None)))

    def __sub__(self, other):
        return self+(-1)*other

    def __rmul__(self, factor):
        def scale(d):
            return {k: factor*x for k, x in d.items()}
        return _Series(scale(self.c), ((self, scale),))

    def permute(self, *axes):
        axes = (0,)+tuple(a+1 for a in axes)
        inverse = tuple(np.argsort(axes))
        def back(g):
            return {k: x.transpose(inverse) for k, x in g.items()}
        return _Series({k: x.transpose(axes) for k, x in self.c.items()}, ((self, back),))

    def reverse(self):
        seen, order = set(), []
        def visit(node):
            if node in seen:
                return
            seen.add(node)
            for parent, _ in node.parents:
                visit(parent)
            order.append(node)
        visit(self)
        self.grad = {0: np.ones_like(self.c[0])}
        for node in reversed(order):
            for parent, op in node.parents:
                g = node.grad if op is None else op(node.grad)
                parent.grad = _merge(parent.grad, g)
            if node.parents:
                node.grad = {}
                node.c = {}


def _mul(a, b, rule=",->"):
    left, target = rule.split("->")
    i, j = left.split(",")
    def expr(x, y, z):
        return f"w{x},w{y}->w{z}"
    def left_pull(g):
        return _product(g, b.c, expr(target, j, i))
    def right_pull(g):
        return _product(g, a.c, expr(target, i, j))
    return _Series(_product(a.c, b.c, expr(i, j, target)), ((a, left_pull), (b, right_pull)))


def _exp_metric(identity, q, dq, qt, degree):
    """Metric, inverse, covariant gradient and time derivative of exp(Q)."""
    m, inv = identity, identity
    dm, mt = dq, qt
    power, diff, rate = q, dq, qt
    m, inv = m+q, inv-q
    for j in range(2, degree+1):
        diff = (1/j)*(_mul(diff, q, "aik,kj->aij")+_mul(power, dq, "ik,akj->aij"))
        rate = (1/j)*(_mul(rate, q, "ik,kj->ij")+_mul(power, qt, "ik,kj->ij"))
        power = (1/j)*_mul(power, q, "ik,kj->ij")
        m, inv = m+power, inv+((-1)**j)*power
        dm, mt = dm+diff, mt+rate
    return m, inv, dm, mt


def _space(s, ds, f, df, inv, dm, eye, ell):
    """Integrate the divergence of the connection difference once by parts."""
    mul = _mul
    scale = mul(s, s)
    sf = mul(s, f)
    w = mul(scale, f)
    dw = mul(scale, df, ",i->i")+2*mul(sf, ds, ",i->i")
    connection = .5*mul(inv, dm+dm.permute(1, 0, 2)-dm.permute(1, 2, 0), "kl,ijl->kij")
    product = mul(connection, connection, "kil,ljk->ij")
    curvature = mul(w, mul(inv, 2*eye+product, "ij,ij->"))
    curvature = curvature-mul(dw, mul(inv, connection, "ij,kij->k"), "k,k->")
    energy = mul(mul(inv, ds, "ij,j->i"),
                 6*mul(f, ds, ",i->i")+4*mul(s, df, ",i->i"), "i,i->")
    return curvature+energy-(2*ell)*mul(w, scale)


def _kinetic(s, ds, st, f, b, db, m, inv, dm, mt, eye, degree):
    """Normal rates in a frame with arbitrary coordinate shift."""
    mul = _mul
    speed = st-mul(b, ds, "i,i->")
    drag = mul(db, m, "ik,kj->ij")
    cov = mt-mul(b, dm, "k,kij->ij")-drag-drag.permute(1, 0)
    rate = mul(inv, cov, "ik,kj->ij")
    div = mul(db, eye, "ij,ij->")
    shear = .25*mul(rate, rate, "ij,ji->")-mul(div, div)
    energy = mul(mul(s, s), shear)+4*mul(mul(s, speed), div)-6*mul(speed, speed)
    # The two velocities start at order one. The inverse lapse therefore only
    # enters through order degree-2 in an action term of the requested degree.
    if degree == 2:
        return energy
    one = _Series({0: f.c[0]})
    h = f-one
    inverse = one-h
    if degree >= 4:
        h2 = mul(h, h)
        inverse = inverse+h2
        if degree >= 5:
            inverse = inverse-mul(h2, h)
            if degree >= 6:
                inverse = inverse+mul(h2, h2)
    return mul(energy, inverse)


def _gradient(bg, waves, ns):
    """Action gradient at the input mode sum, before projection onto test profiles."""
    base = np.repeat if ns > 1 else lambda x, n: x
    scale = base(np.asarray(bg.S), ns)
    ds = np.zeros((len(scale), 3))
    ds[:, 0] = base(np.asarray(bg.Sr), ns)
    identity = _Series({0: np.broadcast_to(np.eye(3), (len(scale), 3, 3))})
    reference = {"s": scale, "ds": ds, "f": np.ones_like(scale)}
    variables = {}
    for name in waves[0]:
        a = {0: reference[name]} if name in reference else {}
        for j, wave in enumerate(waves):
            x = wave[name]
            if np.any(x):
                a[1 << j] = x
        variables[name] = _Series(a)
    s, ds, st, f, df, b, db, q, dq, qt = variables.values()
    degree = len(waves)+1
    m, inv, dm, mt = _exp_metric(identity, q, dq, qt, degree)
    space = _space(s, ds, f, df, inv, dm, identity, bg.ell)
    kinetic = _kinetic(s, ds, st, f, b, db, m, inv, dm, mt, identity, degree)
    (space+kinetic).reverse()
    key = (1 << len(waves))-1
    return {name: a.grad[key] for name, a in variables.items() if key in a.grad}


def _jets(y, wave, key, z, batch=None):
    """One or several profile columns in the increasing-latitude frame."""
    x, t = np.sqrt(y), np.sqrt(1-y)
    parts = [np.asarray(getattr(wave, name)) for name in ("u", "ur", "h", "hr", "b", "br", "q", "qr")]
    if batch is not None:
        x, t = np.repeat(x, batch.stop-batch.start), np.repeat(t, batch.stop-batch.start)
        parts = [v[:, batch].reshape((len(x),)+v.shape[2:]) for v in parts]
    u, ur, h, hr, b, br, q, qr = parts
    f, g = 1j*key[0]/x, 1j*key[1]/t
    bu, qu = [br], [qr]
    for axis, coeff, freq in ((1, t/x, f), (2, -x/t, g)):
        c = np.zeros((len(x), 3, 3))
        c[:, axis, 0], c[:, 0, axis] = coeff, -coeff
        bu.append(freq[:, None]*b+np.einsum("nij,nj->ni", c, b))
        qu.append(freq[:, None, None]*q+c@q-q@c)
    return dict(s=u, ds=np.stack((ur, f*u, g*u), axis=1), st=-1j*z*u,
                f=h, df=np.stack((hr, f*h, g*h), axis=1),
                b=b, db=np.stack(bu, axis=1), q=q, dq=np.stack(qu, axis=1), qt=-1j*z*q)


def _tests(bg, tests, key, z):
    """Use the adjoint spatial test and integrate its time derivative by parts."""
    count = tests.u.shape[1]
    arrays = _jets(bg.y, tests, key, np.conjugate(z), slice(0, count))
    return {k: a.reshape(len(bg.y), count, -1).conj() for k, a in arrays.items()}


def _pair(bg, basis, force, size):
    if not force:
        return np.zeros((next(iter(basis.values())).shape[1], size), complex)
    w = -np.asarray(bg.w)/(2*bg.gamma)
    return sum(np.einsum("nic,njc,n->ij", basis[k], v.reshape(len(w), size, -1), w, optimize=True)
               for k, v in force.items())


def residual(background, waves, tests):
    """Project the source for one unordered product of one to five waves.

    Each wave supplies key=(m,n), z and u,h,b,q with radial derivatives ur,hr,br,qr.
    Values have shape (nodes, ...) with no angular exponential. Tests have a
    second index for the test column. Reuse the same object for repeated factors.
    """
    if not 1 <= len(waves) <= 5:
        raise ValueError("expected one to five input waves")
    key = tuple(sum(items) for items in zip(*(v.key for v in waves), strict=True))
    z = sum(v.z for v in waves)
    fields = [_jets(background.y, v, v.key, v.z) for v in waves]
    g = _gradient(background, fields, 1)
    basis = _tests(background, tests, key, z)
    multiples = prod(factorial(n) for n in Counter(map(id, waves)).values())
    return _pair(background, basis, g, 1)[:, 0]/multiples


def linear(background, tests):
    """Weak linear operator with coordinate time derivatives at tests.z."""
    key, z = tests.key, tests.z
    basis = _tests(background, tests, key, z)
    count = tests.u.shape[1]
    out = np.empty((count, count), complex)
    for j in range(0, count, 12):
        group = slice(j, min(j+12, count))
        size = group.stop-j
        fields = _jets(background.y, tests, key, z, group)
        out[:, group] = _pair(background, basis, _gradient(background, [fields], size), size)
    return out
