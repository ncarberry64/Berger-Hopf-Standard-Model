"""Steady alternatives at the same angular inventories, including all four loads."""
import numpy as np
from scipy.optimize import root

from .exchange_budget import _norm, RADIUS, LOWER
from .exchange_levels import Levels
from .gap_metric import require
from .organize_flow import Response, array, environment, number
from .organize_cost import Reduced


def bound(layer, response):
    r = layer.r
    scalar, spin = _norm(r.v), _norm(layer.spin)
    cap = 2*np.sqrt(2*r.scalar+1)
    scale = np.sqrt(r.a.lam/r.omega2)
    def correction(weights):
        return np.linalg.norm((abs(layer.cross).transpose(0, 2, 1)@weights)*scale, axis=1)
    field = correction(cap)
    def shift(u):
        b = (2*spin+u*field)/layer.unit
        return (abs(response.offset)+abs(layer.l1+layer.susceptibility)@b)/layer.unit
    derivative = shift(RADIUS)@field
    require(derivative < .0024, "angular cost derivative")
    def pressure(u):
        return .47+.003*u+.038*u*u
    # Divide the stationary transverse dilation equation by u and absorb pressure.
    cap_u = (.136+.0024+.003*pressure(RADIUS))/(2-.076*pressure(RADIUS))
    require(0 < cap_u < .09, "steady transverse radius")
    u = .09
    tensor = np.array([_norm(s.t)+np.linalg.norm(scale*_norm(s.mag))*u+
                       scalar@abs(s.G)@cap for s in Reduced(layer).stress])
    pieces = [abs(r.a.mu), r.a.lam*scalar@(cap/r.gauss), u*np.linalg.norm(scale*_norm(r.p)),
              shift(u)@(spin+u*correction(scalar)),
              pressure(u)*np.linalg.norm(np.sqrt(np.diag(response.shape))*tensor)]
    require(sum(pieces) < .273, "steady perturbation cap")
    p = .5*(1-np.sqrt(1-4*(.273/13)**2))
    return dict(angular_derivative=number(derivative), transverse_cap=number(cap_u),
                charged_caps=array(pieces), minority=number(p))


def contraction(layer, response):
    r = layer.r
    u = .09
    scalar, spin = _norm(r.v), _norm(layer.spin)
    cap = 2*np.sqrt(2*r.scalar+1)
    scale = np.sqrt(r.a.lam/r.omega2)
    full = abs(layer.cross).transpose(0, 2, 1)*scale[None, :, None]
    cross = np.linalg.norm(full@scalar, axis=1)
    b = spin+u*cross
    a = abs(layer.l1+layer.susceptibility)/layer.unit**2
    f = abs(response.offset)/layer.unit+2*a@b
    m = np.linalg.norm(scale*_norm(r.p))
    stress = Reduced(layer).stress
    t = np.array([_norm(s.t)+scalar@abs(s.G)@cap for s in stress])
    g = np.array([scalar@abs(s.G)@scalar for s in stress])
    mag = np.array([np.linalg.norm(scale*_norm(s.mag)) for s in stress])
    h = np.array([max(_norm(s.B/np.sqrt(np.outer(r.omega2, r.omega2))), _norm(s.W))
                  for s in stress])
    def weighted(x):
        return np.linalg.norm(np.sqrt(np.diag(response.shape))*x)
    d = .47+.003*u+.038*u*u
    t0, g0, m0, h0 = map(weighted, (t+u*mag, g, mag, h))
    v = m0+u*h0
    first = 4*(r.a.lam*scalar@(scalar/r.gauss)+b@a@b+t0*t0+d*g0)
    second = m+f@cross+2*b@a@cross+2*t0*v+d*m0
    third = 2*cross@a@cross+2*v*v+d*h0
    gap = 1-2*.273
    mixing = abs(r.a.mu)/gap
    lipschitz = np.sqrt((1+gap)**-2+r.a.m*(2*mixing/gap)**2)
    rate = max(lipschitz*(first+second), 2*second+third)
    require(m+f@cross+d*v < .071 and d*h0 < .018 and abs(r.a.mu) < .00045,
            "transverse ball and block coupling")
    require(lipschitz < .689 and rate < .412, "stationary contraction")
    return dict(pressure_caps=array([t0, g0, m0, h0]), self_map=number(m+f@cross+d*v),
                slope=array([first, second, third]), projector=number(lipschitz),
                contraction=number(rate))



def solve(layer, response, levels, index):
    """A real column with global phase rotation. The Maxwell velocity is zero."""
    r = layer.r
    m = r.size
    n = r.a.field_order

    def equations(z, summary=False):
        x, field, freq = z[:m], z[m:-1], z[-1]
        state = np.r_[x, np.zeros(m), field, np.zeros(n)]
        source = layer.sources(state)
        a, b = response.shifts(source[2]/layer.unit)
        load = response.stress.evaluate(state, np.zeros(4))[0]
        strain = -response.shape@load
        dx = layer.rate(state, source, (a-b)/layer.unit, freq)
        dx += response.stress.evaluate(state, strain)[1]
        if not summary:
            return np.r_[dx[m:2*m], dx[-n:]/r.omega2, x@x-1]
        contact = layer.prepared(state)
        u, v = layer.shifted(source[2], layer.loop.bulk@contact[1],
                             layer.loop.bulk@contact[2], contact[3])
        pressure = load+np.linalg.solve(response.shape, strain)
        energy = response.minimum(state, source[2]/layer.unit)
        check = max(np.max(abs(dx)), np.max(abs(a-u)), np.max(abs(b-v)),
                    np.max(abs(pressure)), abs(x@x-1))
        # Check the fixed point independently in free coordinates.
        h = np.diag(levels.e)+levels.channels(source, field, a, b, strain).sum(axis=0)
        eig, vectors = np.linalg.eigh(h)
        j = int(sum(levels.e < levels.e[index]))
        c = levels.p.T@x
        c = c/np.linalg.norm(c)
        projected = vectors[:, j]
        defect = max(np.linalg.norm(c-projected*(projected@c)),
                     np.linalg.norm(dx[-n:]/np.sqrt(r.a.lam*r.omega2)))
        require(abs(eig[j]-freq) < 1.e-9 and defect < 1.e-9, "fixed point map")
        weight = abs(c)**2
        return dict(level=number(levels.e[index]), frequency=number(freq),
                    live=number(energy), contrast=number(1-2*x@r.mass@x),
                    angular=number(np.linalg.norm(source[2])),
                    positive=number(sum(weight[levels.e > 0])),
                    overlap=number(weight[index]), strain=array(strain),
                    residual=number(check), fixed_point_defect=number(defect))

    seed = np.r_[levels.p[:, index], np.zeros(n), levels.e[index]]
    sol = root(equations, seed, tol=1.e-11)
    data = equations(sol.x, True)
    require(data["overlap"] > .99 and data["residual"] < 1.e-8, "steady branch")
    return data


def audit(electron, history):
    layer = environment(electron, 5, 7, 10)
    levels = Levels(layer)
    response = Response(layer)
    m = layer.r.a.m
    for op in (levels.spin, levels.direct, levels.mixed, levels.v, levels.magnetic):
        require(not np.any(op[..., :m, m:]), "block preserving feedback")
    limits = bound(layer, response)
    control = contraction(layer, response)
    budget = history["periods"][-1]["live"]
    floor = (13-budget-LOWER)/66
    require(floor > limits["minority"], "positive majority excluded at rest")
    branches = [solve(layer, response, levels, i) for i in range(len(levels.e))]
    return dict(limits=limits, budget=budget, negative_required=number(floor),
                branches=branches, control=control, stationary_class_only=True, selected=False)
