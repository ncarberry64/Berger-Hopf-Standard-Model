"""Energy tests at fixed angular inventory. No occupations are frozen by the dynamics."""
from math import comb

import numpy as np

from .gap_metric import require
from .organize_cost import Reduced
from .organize_flow import Response, array, environment, number
from .recurrence_live import column, coordinates, loaded
from .recurrence_pressure import MEAN


LOWER = .111
UPPER = .185
RADIUS = 9.


def _norm(matrix):
    """Operator norms of real symmetric vertices."""
    return np.max(abs(np.linalg.eigvalsh(matrix)), axis=-1)


def envelope(layer, response):
    """Bound all normalized columns and exclude crossing a transverse energy shell."""
    r = layer.r
    lam, omega = r.a.lam, np.sqrt(r.omega2)
    rho = 2*np.sqrt(2*r.scalar+1)
    drive = np.sqrt(lam*np.sum((_norm(r.p)/omega)**2))
    weights = 6/layer.loop.scale**2/MEAN
    require(np.max(abs(response.shape - np.diag(weights))) < 1.e-12, "four shape stiffnesses")
    pressure = []
    for s in Reduced(layer).stress:
        pressure.append([2*_norm(s.t) + .5*rho@abs(s.G)@rho,
                         2*np.sqrt(lam*np.sum((_norm(s.mag)/omega)**2)),
                         max(_norm(s.W), _norm(s.B/np.outer(omega, omega)))])
    coeff = np.sqrt(weights@np.square(pressure))
    require(drive < .068 and np.all(coeff < [.47, .003, .038]), "stress and magnetic caps")
    # Worst signed free energy, plus the mass correction in the two-block Hamiltonian.
    floor = response.base - 2*abs(r.a.mu)
    u = RADIUS
    shell = floor - 53 + u*u - .136*u - .5*(.47 + .003*u + .038*u*u)**2
    slope = .003 + .038*u
    low = floor - .5*.47**2 - (.136 + .47*slope)**2/(4*(1-.5*slope**2))
    # At zero transverse data, bound the positive angular cost and drop the strain credit.
    b = 2*_norm(layer.spin)/layer.unit
    x = b + abs(layer.mass*layer.skin.c[0]*layer.inventory/(layer.mass+1/6))
    high = (response.base + 2*abs(r.a.mu) + .5*lam*np.sum(rho**2/r.gauss)
            + .5*(x@abs(layer.l1)@x + b@abs(layer.susceptibility)@b))
    require(shell > 20 and low > -LOWER and high < UPPER, "connected energy envelope")
    return dict(pressure=array(coeff), magnetic=number(drive), shell_radius=u,
                shell_floor=number(shell), connected_correction=number(low),
                zero_transverse_correction=number(high))


def _pair(layer, response, v, levels, i, j, p, live):
    """Bound all relative phases of the zero-transverse trial via Bernstein coefficients."""
    r = layer.r
    a, b = np.rint(2*levels[[i, j]]).astype(int).tolist()
    free = a*(1-p) + b*p
    data = []
    nodes = np.linspace(0., 1., 5)
    for x in 2*nodes - 1:
        phase = x + 1j*np.sqrt(1-x*x)
        c = np.r_[np.sqrt(1-p)*phase*v[:, i] + np.sqrt(p)*v[:, j], np.zeros(r.a.m)]
        trial = np.r_[c.real, c.imag, np.zeros(2*r.a.field_order)]
        cost = response.minimum(trial, layer.sources(trial)[2]/layer.unit)
        data.append([cost, 1-2*np.vdot(c, r.mass@c).real])
    basis = np.column_stack([comb(4, k)*nodes**k*(1-nodes)**(4-k) for k in range(5)])
    coef = np.linalg.solve(basis, data)
    lo, hi = coef.min(axis=0), coef.max(axis=0)
    require(lo[1] > 11/128 and free-LOWER < lo[0] <= hi[0] < free+UPPER,
            "pair charge and energy intervals")
    return dict(levels=[a/2, b/2], free=number(free), static_interval=array([lo[0], hi[0]]),
                contrast_floor=number(lo[1]), witness_at_saved_weight=bool(hi[0] < live),
                excluded_at_saved_weight=bool(free-LOWER > live),
                witness_weight_below=number((live-UPPER-a)/(b-a)),
                excluded_weight_above=number((live+LOWER-a)/(b-a)),
                witness_tail_below=number(max(0., live-UPPER-free)/max(53-b, -13-a)),
                necessary_tail=number(max(0., free-LOWER-live)/max(b-13, a+53)))


def audit(electron, record):
    """Recover the weights of both energy signs and compare possible endpoints."""
    late = record["late"]
    saved, last = late["restart"], late["periods"][-1]
    model = saved["model"]
    require((model["winding"], model["degree"], model["radial_order"]) == (5, 7, 10)
            and saved["turns"] == last["turn"] == 288, "matched budget restart")
    layer = environment(electron, 5, 7, 10)
    response = Response(layer)
    require(layer.mass == model["mass"] and layer.loop.scale == model["scale"], "inventory")
    state = loaded(layer, saved)
    c, field = column(layer, state)
    e, modes, band = coordinates(layer)
    signed = np.r_[e, -e]
    weight = abs(np.kron(np.eye(2), modes.T)@c)**2
    require(abs(weight.sum()-1) < 1.e-8 and np.allclose(abs(signed).min(), 6.5)
            and np.allclose(abs(signed).max(), 26.5), "free signed spectrum")
    weight /= weight.sum()
    p = weight[signed > 0].sum()
    live = last["live"]
    radius = np.linalg.norm(field)/np.sqrt(layer.r.a.lam)
    minimum = response.minimum(state, layer.sources(state)[2]/layer.unit)
    require(0 < radius < RADIUS and minimum < live < 9.851, "connected side of shell")
    pairs = [_pair(layer, response, modes, e, i, j, p, live) for i in band[:3] for j in band[3:]]
    return dict(
        status="conditional finite optical energy bounds",
        assumptions=["Unit norm, fixed angular inventories, raw pressure, both mass blocks",
                     "Continuous closed motion from trip 288 with nonincreasing live energy",
                     "Positive free weight is a comparison variable, not a conserved quantity"],
        live=live, positive=number(p), negative=number(1-p), radius=number(radius),
        massless_pair_energy=number(2*signed@weight), minimum_at_saved=number(minimum),
        environmental_excess=number(live-minimum), envelope=envelope(layer, response),
        negative_required=number((13-live-LOWER)/66),
        negative_if_seven_only=number((13-live-LOWER)/36),
        pairs=pairs, reachable_endpoint_derived=False, interval_certified=False,
        empirical_reference=None, relative_error=None, physical_prediction=False,
    )
