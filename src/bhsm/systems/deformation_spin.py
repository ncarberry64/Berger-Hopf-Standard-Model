"""Local spinor matrix elements and frame variations in the optical convention."""
from itertools import combinations, permutations
from math import factorial
from types import SimpleNamespace

import numpy as np

from .gap_metric import require
from .selection_modes import radial

RANK = dict(rho=0, mass=0, chi=0, current=1, spin=1, orbit=1, stress=2)


def rows(y, r, s, count, coeffs):
    """Evaluate one or more columns of the (r,s) Jacobi sector and radial derivatives.

    The upper scalar row has count modes. The lower has the same cutoff
    in scalar harmonic degree. Arrays end with spin row and mass index.
    """
    y = np.asarray(y)
    lower = count-1+(r < 0)+(s < 0)
    c = np.asarray(coeffs)
    require(c.ndim in (1, 2) and len(c) == 2*(count+lower), "spinor sector shape")
    pair = c.reshape(2, count+lower, -1).transpose(1, 2, 0)
    u, du = radial(y, r, s, count)
    d, dd = radial(y, r+1, s+1, lower)
    def apply(a, b):
        value = np.stack((np.einsum("ij,jab->iab", a, pair[:count]),
                          np.einsum("ij,jab->iab", b, pair[count:])), axis=-2)
        return value if c.ndim == 2 else value[:, 0]
    dr = (2*np.sqrt(y*(1-y)))[:, None]
    return SimpleNamespace(y=y, key=(r, s), rows=apply(u, d), radial=apply(dr*du, dr*dd))


def _promote(a, dim, rank):
    """Insert a singleton test axis after latitude if the other operand has one."""
    return a[:, None] if a.ndim == dim+rank-1 else a


def _pauli(x, b, left, right):
    """Pauli spin bilinear resolved in the increasing-y, phi, psi directions."""
    u, d = left[..., 0, :], left[..., 1, :]
    v, w = right[..., 0, :], right[..., 1, :]
    longitudinal = (u*v-d*w).sum(-1)
    cross = (u*w+d*v).sum(-1)
    return np.stack((1j*(d*v-u*w).sum(-1),
                     x*longitudinal-b*cross, b*longitudinal+x*cross), axis=-1)


def bilinear(left, right):
    """Hermitian derivative densities, with angular phase right minus left.

    One of the two waves can be a matrix of trial columns. The left
    argument is conjugated here. The returned arrays omit the occupation
    sign and the radial integration weight.
    """
    dim = max(left.rows.ndim, right.rows.ndim)-2
    y = left.y.reshape((-1,)+(1,)*(dim-1))
    x, b = np.sqrt(y), np.sqrt(1-y)
    u = _promote(left.rows, dim, 2).conj()
    v = _promote(right.rows, dim, 2)
    ru = _promote(left.radial, dim, 2).conj()
    rv = _promote(right.radial, dim, 2)
    t = np.array([1., -1.])
    def dot(a, b):
        return (a*b).sum((-1, -2))
    def current(a, c):
        return _pauli(x, b, a, c*t)
    p = 1j*(dot(ru, v)-dot(u, rv))/2
    flux = 1j*(current(ru, v)-current(u, rv))/2
    orbit, stress = [p], [flux]
    for i, radius in enumerate((x, b)):
        l = (np.arange(2)+left.key[i])[:, None]/radius[..., None, None]
        r = (np.arange(2)+right.key[i])[:, None]/radius[..., None, None]
        orbit.append(.5*(dot(l*u, v)+dot(u, r*v)))
        stress.append(.5*(current(l*u, v)+current(u, r*v)))
    return dict(rho=dot(u, v), mass=dot(u, v[..., ::-1]), chi=dot(u, v*t),
                current=current(u, v), spin=_pauli(x, b, u, v),
                orbit=np.stack(orbit, axis=-1), stress=np.stack(stress, axis=-1))


def contract(test, source):
    """Pair coefficient and bilinear dictionaries without complex conjugation."""
    dim = max(test["rho"].ndim, source["rho"].ndim)
    total = 0.
    for name, rank in RANK.items():
        value = _promote(test[name], dim, rank)*_promote(source[name], dim, rank)
        total = total+(value.sum(axis=tuple(range(-rank, 0))) if rank else value)
    return total


def _comm(a, b):
    return a@b-b@a


def _ax(m):
    """Contraction epsilon_abc m_bc, with no factor 1/2."""
    return np.stack((m[..., 1, 2]-m[..., 2, 1],
                     m[..., 2, 0]-m[..., 0, 2],
                     m[..., 0, 1]-m[..., 1, 0]), axis=-1)


def _gradients(y, wave):
    """Covariant derivative axes first, including rotation of the radial frame."""
    x, b = np.sqrt(y), np.sqrt(1-y)
    q, beta = wave.q, wave.b
    dq, db = [wave.qr], [wave.br]
    for j, (mult, rate) in enumerate(((1j*wave.key[0]/x, b/x), (1j*wave.key[1]/b, -x/b)), 1):
        rot = np.zeros(y.shape+(3, 3))
        rot[..., j, 0] = rate
        rot[..., 0, j] = -rate
        dq.append(mult[..., None, None]*q+_comm(rot, q))
        db.append(mult[..., None]*beta+(rot@beta[..., None])[..., 0])
    wave.dq = np.stack(dq, axis=-3)
    wave.db = np.stack(db, axis=-1)  # D_ij = nabla_j beta_i
    wave.tq = -1j*wave.z*q


def _rate(waves, space):
    """Antisymmetric C dB from the ordered exponential derivative."""
    m = len(waves)
    value = waves[-1].dq if space else waves[-1].tq
    for wave in reversed(waves[:-1]):
        q = wave.q[..., None, :, :] if space else wave.q
        value = _comm(q, value)
    return -_ax(value)/(2**m*factorial(m))


def _triad(waves):
    """Ordered coefficient of lapse times the inverse triad, empty product is I."""
    b = np.eye(3)
    for j, wave in enumerate(reversed(waves[1:]), 1):
        b = (-.5/j)*(wave.q@b)
    if not waves:
        return b
    first = waves[0]
    return first.h[..., None, None]*b-(.5/len(waves))*(first.q@b)


def _frame(waves):
    """Ordered axial spin terms in the Hamiltonian including time dependence."""
    m = len(waves)
    d = waves[-1].db
    for j, wave in enumerate(reversed(waves[:-1]), 1):
        d = (.5/j)*_comm(wave.q, d)
    spin = _ax(d)
    chi = 0.
    if m % 2 == 0:
        spin = spin+_rate(waves, False)
    for k in range(2, m+1, 2):
        rot = _rate(waves[-k:], True)
        triad = _triad(waves[:-k])
        chi = chi+(rot*triad).sum((-2, -1))
        if m == k+1:
            spin = spin-(rot*waves[0].b[..., None]).sum(-2)
    return chi/4, spin/4


def _ordered(bg, waves):
    """A single ordered term in the symmetric derivative."""
    h0 = bg.S
    m = len(waves)
    triad = _triad(waves)
    if not m:
        return dict(rho=bg.V, mass=bg.mu*h0, chi=np.full_like(h0, 1.5),
                    current=-bg.A, spin=np.zeros_like(bg.A), orbit=np.zeros_like(bg.A),
                    stress=np.broadcast_to(triad, h0.shape+(3, 3)))
    w = waves[0]
    chi, spin = _frame(waves)
    chi = chi+.5*np.trace(triad, axis1=-2, axis2=-1)
    current = -(triad@bg.A[..., None]+_triad(waves[:-1])@waves[-1].A[..., None])[..., 0]
    rho = mass = orbit = 0.
    if m == 1:
        rho = w.V+(w.b*bg.A).sum(-1)
        mass = bg.mu*(w.u+w.h*h0)
        orbit = -w.b
        spin = spin-.5*w.b
    elif m == 2:
        rho = (w.b*waves[1].A).sum(-1)
        mass = bg.mu*w.h*waves[1].u
    return dict(rho=rho, mass=mass, chi=chi, current=current,
                spin=spin, orbit=orbit, stress=triad)


def _symmetric(bg, waves, labels):
    """Sum _ordered over all labelled permutations by collecting equal tails.

    The subset recursions use one term per possible first slot. Equal inputs
    share intermediate tensors but retain their full derivative multiplicity.
    Only orders three and above have zero mass, scalar and orbit terms.
    """
    powers = {(): np.eye(3)}
    triads = {(): np.eye(3)}
    shifts, space, time = {}, {}, {}
    depth = len(labels)
    def omit_one(group):
        return [(waves[i], group[:j]+group[j+1:]) for j, i in enumerate(group)]

    for degree in range(1, depth+1):
        for group in dict.fromkeys(combinations(labels, degree)):
            tails = omit_one(group)
            powers[group] = (-.5/degree)*sum(w.q@powers[t] for w, t in tails)
            triads[group] = powers[group]+sum(w.h[..., None, None]*powers[t] for w, t in tails)
            if degree == 1:
                w = waves[group[0]]
                shifts[group] = w.db
                space[group] = -.5*w.dq
                time[group] = -.5*w.tq
            else:
                shifts[group] = (.5/(degree-1))*sum(_comm(w.q, shifts[t]) for w, t in tails)
                if degree <= depth-(depth % 2):
                    space[group] = (.5/degree)*sum(
                        _comm(w.q[..., None,:,:], space[t]) for w, t in tails)
                if depth % 2 == 0:
                    time[group] = (.5/degree)*sum(_comm(w.q, time[t]) for w, t in tails)

    # Each split assigns the suffix to the spatial frame rate and the
    # complementary prefix to the inverse triad, counting labelled slots.
    triad = triads[labels]
    chi = .5*np.trace(triad, axis1=-2, axis2=-1)
    for k in range(2, depth+1, 2):
        for indices in combinations(range(depth), k):
            head = tuple(i for j, i in enumerate(labels) if j not in indices)
            tail = tuple(labels[j] for j in indices)
            chi = chi+.25*(_ax(space[tail])*triads[head]).sum((-2, -1))
    tails = omit_one(labels)
    spin = _ax(shifts[labels])
    if depth % 2 == 0:
        spin = spin+_ax(time[labels])
    else:
        spin = spin-sum((_ax(space[t])*w.b[..., None]).sum(-2) for w, t in tails)
    current = triad@bg.A[..., None]+sum(triads[t]@w.A[..., None] for w, t in tails)
    return dict(stress=triad, chi=chi, spin=spin/4, current=-current[..., 0])


def op(background, waves, *, grouped=False):
    """Zero to sixth mixed variation of the local spinor Hamiltonian.

    Perturbations carry key, z, h, u, q, b, A, V, qr and br. The radial
    derivatives qr and br are in the increasing-y orthonormal direction.
    The full mixed derivative is returned, without multiplicity divisors.
    """
    require(len(waves) <= 6, "spin Hamiltonian through sixth order")
    if not waves:
        return _ordered(background, ())
    dim = max(w.q.ndim for w in waves)-2
    shape = np.broadcast_shapes(*[_promote(w.q, dim, 2).shape[:-2] for w in waves])
    bg = SimpleNamespace(S=_promote(background.S, dim, 0), mu=background.mu,
                         A=_promote(background.A, dim, 1))
    y = _promote(background.y, dim, 0)
    prepared = []
    for wave in waves:
        names = dict(h=0, u=0, q=2, b=1, A=1, V=0, qr=2, br=1)
        arr = {k: _promote(getattr(wave, k), dim, rank) for k, rank in names.items()}
        w = SimpleNamespace(key=wave.key, z=wave.z, **arr)
        _gradients(y, w)
        prepared.append(w)
    out = {k: np.zeros(shape+(3,)*rank, complex) for k, rank in RANK.items()}
    if len(waves) == 6 or (grouped and len(waves) >= 3):
        # Integer labels are assigned in input order, independently of the
        # process's memory layout. Keep the older archives' summation order.
        first = {}
        labels = tuple(first.setdefault(id(w), j) for j, w in enumerate(waves))
        for key, value in _symmetric(bg, prepared, labels).items():
            out[key] += value
        return out
    for ordered in permutations(prepared):
        for key, value in _ordered(bg, ordered).items():
            out[key] += value
    return out


def stationary(bg):
    """Signed stationary spinor densities with mechanical terms still separated."""
    from .coupled_vertex import background
    total = {}
    for sign, r, s, pair, grad in background(SimpleNamespace(a=bg.a), bg.state):
        base = SimpleNamespace(y=bg.y, key=(r, s), rows=np.stack(pair, axis=1),
                               radial=np.stack(grad, axis=1))
        for name, value in bilinear(base, base).items():
            total[name] = total.get(name, 0.)+sign*value
    return total


def static(bg, tests):
    """Signed fixed-spinor Hessian, including the time connection at tests.z.

    Both spin rows are held at the saved background. Maxwell and gravity
    field energies and dynamical matter propagation are handled separately.
    """
    d = stationary(bg)
    j, sigma, chi = d["current"], d["spin"], d["chi"]
    p = (d["stress"]+.5*chi[:, None, None]*np.eye(3)
         -j[:, :, None]*bg.A[:, None, :])
    p = (p+p.swapaxes(-1, -2))*.5
    e = np.zeros_like(p)
    e[:, 1, 2], e[:, 2, 0], e[:, 0, 1] = sigma.T
    e = e-e.swapaxes(-1, -2)
    ix, w = tests.ix, bg.w
    h, u, v = tests.h[:, ix.h], tests.u[:, ix.u], tests.A[:, ix.A]
    b, q = tests.b[:, ix.b], tests.q[:, ix.q]
    out = np.zeros((ix.size, ix.size), complex)

    def pair(l, r):
        # Flatten latitude and all frame components before the matrix product.
        def mat(a):
            return a.swapaxes(0, 1).reshape(a.shape[1], -1)
        return mat(l).conj()@mat(w.reshape((-1,)+(1,)*(r.ndim-1))*r).T

    def mixed(l, r, value):
        out[l, r] = value
        out[r, l] = value.conj().T

    mixed(ix.h, ix.u, bg.mu*pair(h, d["mass"][:, None]*u))
    mixed(ix.h, ix.A, -pair(h, (j[:, None]*v).sum(-1)))
    mixed(ix.b, ix.A, pair(b, d["rho"][:, None, None]*v))
    if q.shape[1] == 0:
        return out
    mixed(ix.h, ix.q, -.5*pair(h, (p[:, None]*q).sum((-2, -1))))
    mixed(ix.q, ix.A, .5*pair(q, j[:, None, :, None]*v[:, :, None, :]))
    # D_beta, dQ in the reference frame. The two families can have
    # different sizes, so compute derivatives on their own subspaces.
    def derivatives(section):
        x = SimpleNamespace(key=tests.key, z=tests.z, b=tests.b[:, section],
                            br=tests.br[:, section], q=tests.q[:, section],
                            qr=tests.qr[:, section])
        _gradients(bg.y[:, None], x)
        return x
    db = derivatives(ix.b).db
    strain = db+db.swapaxes(-1, -2)
    mixed(ix.q, ix.b, pair(q, e[:, None]@strain)/8)
    dq = derivatives(ix.q).dq
    curl = _ax(dq.swapaxes(-2, -1).swapaxes(-3, -2)).swapaxes(-1, -2)
    conn = pair(q, chi[:, None, None, None]*curl)/16
    gyro = -1j*pair(q, e[:, None]@q)/8
    out[ix.q, ix.q] = pair(q, q@p[:, None])/4+conn+conn.conj().T-tests.z*gyro
    return out
