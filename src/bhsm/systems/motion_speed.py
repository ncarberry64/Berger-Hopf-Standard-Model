"""Bounds from the live energy and a tested time derivative of a quadratic observable."""
import numpy as np

from .exchange_budget import _norm
from .exchange_levels import Levels
from .gap_metric import require
from .organize_flow import Response, array, environment, number
from .recurrence_live import loaded

BUDGET = 9.317
TILT = .00822
WEIGHT = .625
# Entries of a skew matrix. Row order within each block, first and second superdiagonals.
# Choose the positive sign for the largest component of each reference eigenvector.
BANDS = (
    (-8.8, -9.5, -9.4, -10.8, -11.8, -9.7, -12.6, -9.1, -12.9, -8.,
     -13.2, -6.9, -17.6, -7.3, -15.8, -1.2, -12.5, .1, .8, 0.,
     -18.7, -.2, -7.2, -3.5, -5.6, -.8, -1.8, -4.4, -2.3, -3.6,
     -4.3, -3., -6.1, -2.4, -3.8, -.8, -1.6, -.2, -1.),
    (-7.4, -2.4, -1.1, 1.9, -5.2, .8, -4.9, 1.4, -4.6, 1.8,
     -3.1, 3.7, -3.8, 1.2, -.6, -1.5, .4, -.3, -.8, .2,
     5.7, -2.8, 23.2, 5.9, 24., 7., 22.2, 7.8, 19.4, 8.8,
     19.7, 9.7, 18.6, 8.9, 16.9, 11., 16.3, 10.2, 13.2),
)


def witness(levels):
    """Return the skew matrix and coefficients of the geometric and angular probes."""
    layer = levels.layer
    order = np.argsort(abs(levels.p), axis=0)
    top = levels.p[order[-1], np.arange(levels.size)]
    runner = levels.p[order[-2], np.arange(levels.size)]
    require(np.min(abs(top)-abs(runner)) > .16, "reference basis signs")
    signs = np.sign(top)
    m = layer.r.a.m
    k = np.zeros_like(levels.p)
    i, j = np.triu_indices(m, k=1)
    i, j = i[j-i <= 2], j[j-i <= 2]
    for b, entries in enumerate(BANDS):
        k[i+b*m, j+b*m] = entries
    k = (k-k.T)*np.outer(signs, signs)
    response = layer.l1-layer.susceptibility
    probe = np.r_[.05427, .03536, np.zeros(5)]/np.diag(response)
    return k, probe, probe@response


def envelopes(levels, weight, angular, scale, skew):
    """Bound each generator contribution or commutator in the optical energy metric."""
    layer, r = levels.layer, levels.layer.r
    cap = 2*np.sqrt(2*r.scalar+1)

    def norms(v):
        return _norm(v if skew is None else skew@v-v@skew)

    scalar = norms(levels.v)
    cross = np.linalg.norm((abs(layer.cross).transpose(0, 2, 1)@scalar)*scale, axis=1)
    mixed = np.linalg.norm(norms(levels.mixed)*scale, axis=1)
    strain = abs(levels.scalar)@cap@scalar
    electric = r.a.lam*scalar@(cap/r.gauss)
    if skew is not None:
        return np.array([electric, np.linalg.norm(weight*strain),
                         np.linalg.norm(angular*cross), np.linalg.norm(weight*mixed)])
    return np.array([abs(r.a.mu)+electric, np.linalg.norm(scale*norms(levels.magnetic)),
                     np.linalg.norm(angular*(norms(levels.spin)+9*cross)),
                     np.linalg.norm(weight*(norms(levels.direct)+strain+9*mixed))])


def bounds(levels):
    """Check a population inequality at every normalized state on the retained energy component."""
    layer, r = levels.layer, levels.layer.r
    k, probe, z = witness(levels)
    weight = np.sqrt(np.diag(Response(layer).shape))
    angular = np.sqrt(2*layer.loop.a)/layer.unit
    scale = np.sqrt(r.a.lam/r.omega2)
    cost = .001+.47**2+(.136+2*.47*.345)**2/(4*(.4-.345**2))
    caps = envelopes(levels, weight, angular, scale, None)
    limits = np.array([.0051, .068, .312, .241])
    speed = np.linalg.norm(limits[1:]/np.sqrt([.6, .5, .25]))
    require(cost < .42 and np.all(caps < limits) and speed < .66, "moving Hamiltonian budget")
    remainder = envelopes(levels, weight, angular, scale, k)
    require(np.all(remainder < [.10, .002, .04, .04]), "nonlinear derivative terms")

    def comm(v):
        return k@v-v@k

    obs = 2*np.einsum("j,jab->ab", z, levels.spin)
    cross = np.einsum("j,jkl->kl", z, layer.cross)
    em = 2*np.einsum("kab,kl,l->lab", levels.v, cross, scale)
    e = np.diag(levels.e)
    matrix = obs+TILT*(2*e+comm(e+levels.mass))
    matrix[levels.first, levels.first] -= 1
    linear = np.concatenate((
        TILT*angular[:, None, None]*comm(levels.spin)/np.sqrt(.40),
        TILT*weight[:, None, None]*comm(levels.direct)/np.sqrt(.19),
        (em+TILT*scale[:, None, None]*comm(levels.magnetic))/np.sqrt(.45)))
    matrix -= np.sum(linear@linear, axis=0)/(4*TILT)
    low = np.linalg.eigvalsh(matrix)[0]
    threshold = TILT*(BUDGET+.42+.11)-low
    endpoint = 2*TILT*np.linalg.norm(k, 2)
    gain = np.linalg.norm(probe)*layer.unit*layer.loop.scale
    require(threshold < .543 and gain < 17600 and endpoint < .762, "population to angular field")
    return dict(energy_credit=number(cost), generator=array(caps), slope=number(speed),
                remainder=array(remainder), eigenvalue=number(low), threshold=number(threshold),
                geometric_probe=array(probe), source_probe=array(z),
                gain=number(gain), boundary=number(endpoint),
                asymptotic_floor_at_mean_625=number((WEIGHT-.543)/17600))


def endpoint(levels, record):
    """Instantaneous row rotation at the restart, allowing any surrounding data at this energy."""
    c = levels.amplitudes(loaded(levels.layer, record["restart"]))
    c /= np.linalg.norm(c)
    live = record["periods"][-1]["live"]
    w = abs(c)**2
    g = w[levels.first]
    negative = levels.e < 0
    q = sum(w[negative])
    free = 2*levels.e@w
    cap = .0051+.66*np.sqrt(live-free+.42)
    omega = levels.e[levels.first]-levels.e[negative]@w[negative]/q
    speed = omega*np.sqrt(g*q)-cap
    return dict(live=live, free=number(free), ground=number(g), negative=number(q),
                operator_cap=number(cap), mean_free_gap=number(omega),
                rotation_floor=number(speed/np.sqrt(g*q)), speed_floor=number(speed))


def audit(electron, record):
    """Use the existing trip 432 state without evolving it."""
    require(record["restart"]["turns"] == record["periods"][-1]["turn"] == 432 and
            record["periods"][-1]["live"] < BUDGET, "saved moving state")
    levels = Levels(environment(electron, 5, 7, 10))
    require(record["levels"] == array(levels.e), "reference energies")
    q_min = (13-BUDGET-.111)/66
    q_max = 1-WEIGHT
    ratio = .0051/np.sqrt(WEIGHT*q_min)+.66*np.sqrt((66-(13-BUDGET-.42)/q_max)/WEIGHT)
    require(q_min > .054 and ratio < 6.4, "mixed motion bound")
    return dict(conditional=True, weight=WEIGHT, limits=bounds(levels),
                endpoint=endpoint(levels, record), negative_min=number(q_min),
                ratio_cap=number(ratio), uniform_speed_floor=number(6.6*np.sqrt(WEIGHT*.054)),
                variance_fraction_floor=number((1-6.4/13)/2),
                sustained_occupation_proved=False, physical_prediction=False)
