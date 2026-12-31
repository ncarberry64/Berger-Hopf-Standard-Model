"""Charged angular momentum, radial transport and torque on the moving parent."""
import numpy as np
from numpy.polynomial import legendre as leg

from . import two_cap_charge as tc, triad as tr, fourth_mean as fm
from .gap_metric import require


# Every entry is a signed pair in the raw (phi, psi) convention.
LOCAL = ("canonical", "kinetic", "canonical_flux", "kinetic_flux",
         "frame", "potential", "lorentz")
BUDGET = ("canonical", "kinetic", "canonical_inflow", "kinetic_inflow",
          "canonical_sweep", "kinetic_sweep", "frame", "potential",
          "lorentz", "canonical_residual", "kinetic_residual")


def densities(waves, p):
    """Signed spinor bilinears and symmetric rotation weights on each pair."""
    values = {}
    for a, b in tc._products(p):
        for j, (l, r) in enumerate(zip(waves[a].bra, waves[b].ket, strict=True)):
            pair = tr.spin.bilinear(l, r)
            m = .5*(np.asarray(l.key)+np.asarray(r.key)+1)
            pair["rotation"] = pair["rho"][:, None]*m
            pair["current_rotation"] = pair["current"][:, :, None]*m
            for name, item in pair.items():
                values[name] = values.get(name, 0)+(-1)**j*item
    return values


def profiles(bg, fields, means=None):
    """Form all angular products before extracting the degree 0, 2 and 4 means.

    Return the proper volume per dy and the components in LOCAL order,
    each with shape (latitude, observable, axis) after the volume column.
    """
    y = bg.y
    radius = np.sqrt(np.column_stack((y, 1-y)))
    factor = 2*np.sqrt(y*(1-y))
    _, volume = tc.cx.scalars(bg, fields)
    waves = {(): bg, **fields}
    data = {p: densities(waves, p) for p in waves}

    # H is the local Hermitian derivative form. Only nonzero angular keys
    # require the entire form for the torque. The differential coefficient
    # R and shift alone give both radial currents at angular weight zero.
    ops, velocity, radial, powers = {}, {}, {}, {}
    triad = {(): np.broadcast_to(np.eye(3), (len(y), 3, 3))}
    zero = np.zeros((len(y), 3))
    for p in sorted(waves, key=len):
        if p:
            terms = powers[p] = [-.5*fields[p].q]
            for k in range(2, len(p)+1):
                terms.append((-.5/k)*sum(fields[a].q@powers[b][k-2]
                                         for a, b in fm.splits(p) if len(b) >= k-1))
            triad[p] = sum(terms) + fields[p].h[:, None, None]*np.eye(3)
            triad[p] += sum(fields[a].h[:, None, None]*sum(powers[b]) for a, b in fm.splits(p))
            if any(fields[p].key):
                ops[p] = fm.hamiltonian(bg, fields, p)
        U = np.zeros_like(zero, dtype=complex)
        W = np.zeros_like(radius, dtype=complex)
        for a, b in tc._products(p):
            R, d = triad[a], data[b]
            beta = fields[a].b if a else zero
            U += np.einsum("nij,ni->nj", R, d["current"])-beta*d["rho"][:, None]
            W += np.einsum("ni,nij->nj", R[:, :, 0], d["current_rotation"])
            W -= beta[:, :1]*d["rotation"]
        velocity[p] = U
        radial[p] = W*factor[:, None]

    rows = {}
    if means is None:
        means = tc.MEANS
    for p in means:
        J = data[p]["rotation"]
        F = radial[p]
        K, G = J.copy(), F.copy()
        total, potential, lorentz = [np.zeros_like(J, dtype=complex) for _ in range(3)]
        for a, b in tc._products(p):
            wave, d, U = waves[a], data[b], velocity[b]
            A = wave.A[:, 1:]*radius
            K -= d["rho"][:, None]*A
            G -= factor[:, None]*U[:, :1]*A
            electric = 0
            if a:
                k = 1j*np.asarray(wave.key)
                if any(wave.key):
                    total -= tr.spin.contract(ops[a], d)[:, None]*k
                    potential -= (wave.V*d["rho"]-(wave.A*U).sum(axis=1))[:, None]*k
                electric = 1j*wave.z*A-wave.V[:, None]*k
            lorentz += d["rho"][:, None]*electric+radius*np.cross(U, wave.B)[:, 1:]
        rows[p] = np.stack((J, K, F, G, total-potential, potential, lorentz), axis=1)
    require(np.max(abs(rows[()][:, 2:])) < 1.e-12, "stationary radial flux and torque")
    return {p: volume[p] for p in means}, rows


def projection(bg, cut, upper, count):
    """Cap integral, value and y derivative at the stationary latitude."""
    x = 2*cut-1
    coeff = leg.legvander(2*bg.y-1, count-1).T*bg.w
    coeff *= (2*np.arange(count)+1)[:, None]
    eye = np.eye(count)
    primitive = .5*leg.legint(eye)
    integral = leg.legval(x, primitive)
    if upper:
        integral = leg.legval(1., primitive)-integral
    else:
        integral -= leg.legval(-1., primitive)
    return np.stack((integral, leg.legval(x, eye), 2*leg.legval(x, leg.legder(eye))))@coeff


def cap(bg, zs, volume, rows, cut, upper, count=96, means=None):
    """Separate flux, moving-face sweep and independent interior torques."""
    sign = -1 if upper else 1
    weights = projection(bg, cut, upper, count)
    edge = {p: np.einsum("in,njk->ijk", weights, v) for p, v in rows.items()}
    vol = {p: weights@v for p, v in volume.items()}
    share = vol[()][0]/(bg.w@volume[()])
    shift, speed, budget = {}, {}, {}
    _, face, slope = edge[()]
    if means is None:
        means = tc.MEANS
    for p in sorted(means[1:], key=len):
        pairs = [(a, b) for a, b in fm.splits(p) if a in shift and b in shift]
        v = vol[p][0]+sign*sum((vol[a][1]+.5*vol[()][2]*shift[a])*shift[b] for a, b in pairs)
        shift[p] = (share*(bg.w@volume[p])-v)/(sign*vol[()][1])
        rate = -1j*tr.frequency(zs, p)
        speed[p] = rate*shift[p]
        integral = edge[p][0]+sign*(face*shift[p]+sum(
            (edge[a][1]+.5*slope*shift[a])*shift[b] for a, b in pairs))
        flux = edge[p][1, 2:4]+sum(edge[a][2, 2:4]*shift[b] for a, b in pairs)
        sweep = face[:2]*speed[p]+sum(
            (edge[a][1, :2]+slope[:2]*shift[a])*speed[b] for a, b in pairs)
        budget[p] = assemble(rate, integral, -sign*flux, sign*sweep)
    return edge[()][0, :2].real, budget


def assemble(rate, integral, inflow, sweep):
    """Turn rates into cumulative impulses from the zero-excess past."""
    torque = integral[4:]
    defect = rate*integral[:2]-inflow-sweep-torque[0]-torque[1:]
    return np.vstack((integral[:2], inflow/rate, sweep/rate, torque/rate, defect/rate))


def whole(bg, zs, rows):
    """There is no exterior flux on the complete surface."""
    bare = np.zeros((2, 2))
    def val(p):
        return np.einsum("i,ijk->jk", bg.w, rows[p])
    return val(())[:2].real, {p: assemble(-1j*tr.frequency(zs, p), val(p), bare, bare)
                               for p in tc.MEANS[1:]}


def subtract(first, *others):
    return (first[0]-sum(x[0] for x in others),
            {p: v-sum(x[1][p] for x in others) for p, v in first[1].items()})


def marks(parts, zs, lapse, launch, phase=(.4, -.7, 1.), fraction=1/16):
    """Values at the proper ages 0, 2 pi and 4 pi, with endpoint correction."""
    amp = fraction*launch*np.exp(1j*np.array(phase))
    out = []
    for age in (0., 2*np.pi, 4*np.pi):
        t = age/lapse[()]
        value = 0.
        for p in tc.MEANS[1:]:
            rate = -1j*tr.frequency(zs, p)
            factor = tc._factor(p, amp)
            val = parts[p]*np.exp(rate*t)
            for a, b in fm.splits(p):
                if a in parts and b in parts:
                    u, v = [-1j*tr.frequency(zs, i) for i in (a, b)]
                    val -= (lapse[a]/lapse[()])*(np.expm1(u*t)/u)*v*parts[b]*np.exp(v*t)
            value += (factor*val).real
        out.append(value)
    return np.stack(out)
