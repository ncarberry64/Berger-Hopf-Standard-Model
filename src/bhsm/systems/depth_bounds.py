"""Comparison with the prepared rotation, conditional on finite coefficient checks."""
import numpy as np
from scipy.linalg import eigh

from . import depth_local as m
from .gap_metric import require


def constants(c, orbit):
    psi, _, _, _, occ = orbit
    density = (abs(m.reconstruct(c, psi))**2).sum(axis=(0, 1))@abs(occ)
    row = c.field/c.s[:, None]/np.sqrt(c.norm)
    scalar = (c.primitive.T/c.w[:, None])*np.sqrt(c.w/(c.norm*c.weight*c.s**4))

    def pair(table):
        linear = np.linalg.norm(np.sqrt(c.w*density)[:, None]*table, ord=2)
        wt = c.w*np.linalg.norm(table, axis=1)
        quadratic = np.linalg.eigvalsh((c.basis.swapaxes(-1, -2)*wt)@c.basis).max()
        return linear, quadratic

    return np.array([*pair(row), *pair(scalar), *pair(row/np.sqrt(c.eig))])


def envelope(d0, field0):
    """Upper rectangles, including a provision for stationary residual in each norm."""
    a, b, g, h, k, l = LIMITS
    d, field, departure = d0, field0, 0.
    dt = 6.284/4096
    for _ in range(4096):
        u, v = d+.01*dt, field+.025*dt
        q = 2*g*u+h*u*u
        sd, sf = g*q+k*v+1.e-9, 2*a*u+b*u*u+1.e-9
        require(sd < .01 and sf < .025, "time comparison slopes")
        d += dt*sd
        field += dt*sf
        departure += dt*((g+h*d0)*q+(k+l*d0)*v+1.e-9)
    return np.array([d, field, departure])


LIMITS = np.array([.1555, 5.81, .0421, .542, .062, .494])


def inner(c, y, v):
    """Sine expansions of all the spatial functions on the two caps."""
    rho = np.arccos(c.t)
    freq = np.arange(1, len(c.eig)+1)
    design = np.sin(np.outer(rho, freq))
    tr = np.linalg.lstsq(design, c.field, rcond=None)[0]
    require(np.max(abs(design@tr-c.field)) < 2.e-9, "angular wave representation")
    test = np.linspace(3*np.pi/8, 5*np.pi/8, 4097)
    step = np.pi/8/4096
    modes = np.sin(np.outer(test, freq))@tr
    # Cauchy for a row, triangle inequality for a 3-vector.
    norm = np.linalg.norm(modes, axis=1).max()+step*np.linalg.norm(freq)*np.linalg.norm(tr, 2)

    def minimum(coeff):
        return (np.linalg.norm(modes@coeff, axis=1).min()
                -step*(freq@np.linalg.norm(tr@coeff, axis=1)))

    return np.array([norm, minimum(y), minimum(v)])


def radial(psi, c):
    """Projection onto positive angular eigenvalue, first normal overtone, both mass signs."""
    return psi[:, c.lam > 0, 1]


def comparison(c, orbit, starts, larger=False):
    psi, y, v, omega, occ = orbit
    const = constants(c, orbit)
    require(np.all(const < LIMITS), "coefficient bounds")
    low, high, kick, depart = ((.02069, .02072, .0293, .0154) if larger else
                                (.02048, .02051, .0291, .0152))
    displaced = envelope(high, 0.)
    kicked = envelope(0., kick)
    require(max(displaced[1], kicked[1]) < .0723 and displaced[2] < depart,
            "wave and charged deviation limits")
    row, position, speed = inner(c, y, v)
    require(row < 6. and position > 1.2 and speed > 2.7 and c.eig[0] > 4.,
            "interior reference margins")
    q, _, _ = m.densities(c, m.reconstruct(c, psi), occ)
    residue = m.unpack(c, m.rhs(c, orbit)(0., m.pack(psi, y, v)))
    require(np.linalg.norm(residue[0]*np.sqrt(abs(occ))) < 1.e-9 and
            np.sum(c.eig[:, None]*residue[1]**2+residue[2]**2) < 1.e-18, "orbit residual")
    ham = m.matrix(c, c.poisson@q, y, omega)
    energies, cols = eigh(ham)
    weight = np.sqrt(abs(occ))
    base = np.linalg.norm(radial(psi, c)*weight)
    require(base < .00218, "stationary overtone")
    check = {}
    for name, start in starts.items():
        p, a, b = m.unpack(c, start)
        delta = ((p-psi)*weight).reshape(-1, 4)
        size = np.linalg.norm(delta)
        wsize = np.sqrt(np.sum(c.eig[:, None]*(a-y)**2+(b-v)**2))
        if name.startswith("pulse"):
            require(size == 0 and wsize < kick, "pure wave kick")
            continue
        require(low < size < high and wsize == 0., "charge displacement")
        overlap = cols.T@delta
        idx = np.argmax(abs(overlap), axis=0)
        large = cols[:, idx]*overlap[idx, np.arange(4)]
        tail = np.linalg.norm(delta-large)
        shape = large.reshape(psi.shape)
        outside = shape.copy()
        outside[:, c.lam > 0, 1] = 0
        require(np.linalg.norm(ham@large-large*energies[idx]) < 1.e-9, "frozen eigenvectors")
        leakage = np.linalg.norm(outside)+tail+6.284e-9
        require(leakage < .0021, "frozen displacement leakage")
        check[name] = dict(displacement=round(size, 10), leakage_bound=round(leakage, 10))
    margin = np.sqrt(low**2-.0021**2)-depart-2*.00218
    require(margin > .0008, "radial separation")
    return dict(computed_constants=const.round(9).tolist(), comparison_constants=LIMITS.tolist(),
                inner_row_position_speed=np.round([row, position, speed], 8).tolist(),
                projected_reference=round(base, 10), launches=check,
                displacement_envelope=displaced.round(9).tolist(), pulse_envelope=kicked.round(9).tolist(),
                separation_above=.0008, normalized_electric_above=2.26, normalized_potential_above=.98,
                horizon_R=6.284, conditional_on_finite_coefficients=True, interval_certified=False)
