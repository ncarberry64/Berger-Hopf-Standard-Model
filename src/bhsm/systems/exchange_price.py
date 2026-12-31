"""Cost of repeating measured sources and a bound allowing arbitrary product phases."""
import numpy as np
from scipy.optimize import lsq_linear

from . import cycle_drag, cycle_source, exchange_shear, recurrence_joint
from .exchange_levels import CHANNELS, FREQUENCIES, Levels
from .gap_metric import require
from .organize_flow import array, environment, number
from .recurrence_live import loaded


def complex_array(pair):
    return np.asarray(pair[0])+1j*np.asarray(pair[1])


def factor(layer, weights, n):
    """Rows for the first angular contact and, where present, shear."""
    cost = cycle_drag.transfer(layer, n=n)["cost"]
    allowed = cycle_source.harmonic(layer.skin, n).source
    rank = layer.degree+1-n//2
    lam, basis = np.linalg.eigh(cost.real)
    rows = np.zeros((rank+int(n in (2, 4)), layer.degree+2))
    rows[:rank, :-2] = np.sqrt(lam[-rank:])[:, None]*basis[:, -rank:].T
    if n in (2, 4):
        rows[-1, -2:] = np.sqrt(weights[n//2-1])*np.array(
            [np.sqrt(14)/(504 if n == 2 else -756), 1.])
    require(np.linalg.norm(cost@allowed) < 1.e-10 and
            np.linalg.norm(cost-rows[:, :-2].T@rows[:, :-2]) < 1.e-14,
            "contact factor and permitted drives")
    return rows


def witness(columns):
    """Choose a real direction. Its verified projections alone set the lower bound."""
    weight = np.linalg.norm(columns, axis=0)
    pivot = int(np.argmax(weight))
    first = columns[:, pivot]
    rest = np.delete(columns, pivot, axis=1)
    if np.any(rest):
        unit = max(weight)
        fit = lsq_linear(rest/unit, first/unit, bounds=(-1., 1.), method="bvls", tol=1.e-11)
        direction = first-rest@fit.x
    else:
        direction = first
    size = np.linalg.norm(direction)
    u = direction/size if size else np.zeros_like(first)
    projection = abs(u@columns)
    margin = 2*projection[pivot]-sum(projection)
    return pivot, max(0., margin), projection[pivot]


class Price:
    """Compute positive-frequency costs in the same optical units as mixing."""

    def __init__(self, levels, weights, n):
        self.n = n
        self.factor = factor(levels.layer, weights, n)
        self.i, self.j = np.where(levels.delta == n)
        self.pairs = np.stack((levels.e[self.i], levels.e[self.j]), axis=1)
        op = np.concatenate((levels.spin, levels.shear))
        self.matrix = self.factor@op[:, self.i, self.j]

    def measure(self, row):
        k = self.n//2-1
        product = complex_array(row["resonant"][k])
        source, field = np.split(complex_array(row["spectrum"][k]), 2)
        cost = self.factor@source
        em = self.factor@field
        direct = self.matrix@product
        rest = cost-direct-em
        pivot, margin, size = witness(self.matrix*abs(product))
        leading = self.matrix[:, pivot]*product[pivot]
        floor = max(0., margin-np.linalg.norm(em)-np.linalg.norm(rest))
        require(floor <= np.linalg.norm(cost)+1.e-12, "projected triangle inequality")
        def power(v):
            return number(np.vdot(v, v).real)
        return dict(energy=power(cost), resonant=power(direct), field=power(em),
                    detuned=power(rest), dominant=array(self.pairs[pivot]),
                    isolated=power(leading), coherent=number(np.vdot(cost, leading).real),
                    direct_floor=number(margin**2), floor=number(floor**2),
                    minimum_fraction_removed=number(floor/size if size else 0.))


def population(levels, history):
    at = levels.first
    start, end = (complex_array(c) for c in
                  (history["initial_amplitudes"], history["periods"][-1]["amplitudes"]))
    i, j = levels.i, levels.j
    full = np.zeros((len(CHANNELS), levels.size, levels.size))
    full[:, i, j] = np.asarray(history["integrated"])
    full[:, j, i] = -full[:, i, j]
    gains = full.sum(axis=2)
    flow = full.sum(axis=0)
    residual = gains.sum(axis=0)-abs(end)**2+abs(start)**2
    require(np.max(abs(residual)) < 1.e-6, "cumulative population current")
    transfer = 2*flow[i, j]*(levels.e[i]-levels.e[j])
    channels = 2*gains@levels.e
    return dict(start=array(abs(start)**2), end=array(abs(end)**2),
                channel_work=dict(zip(CHANNELS, array(channels))),
                ground_gain=dict(zip(CHANNELS, array(gains[:, at]))),
                from_each_to_ground=array(flow[at]), into_each=array(gains.sum(axis=0)),
                energy_change=number(2*(abs(end)**2-abs(start)**2)@levels.e),
                residual=number(max(abs(residual))),
                strongest=[dict(levels=array(levels.e[[i[k], j[k]]]), work=number(transfer[k]),
                                into_first=number(flow[i[k], j[k]]))
                           for k in np.argsort(-abs(transfer))[:10]])


def aggregate(data, rows):
    total = {key: np.array([[v[key] for v in trip] for trip in data]) for key in
             ("energy", "floor", "resonant", "direct_floor", "detuned", "field")}
    replay = total["energy"].sum(axis=1)
    actual = np.array([r["contact"]+r["shear"] for r in rows])
    bound = total["floor"].sum(axis=1)
    return dict(by_frequency={key: array(a.sum(axis=0)) for key, a in total.items()},
                repeated=number(sum(replay)), floor=number(sum(bound)),
                actual=number(sum(actual)), min_floor=number(min(bound)),
                floor_fraction_min=number(min(bound/replay)),
                price_over_observed=array([min(replay/actual), max(replay/actual)]),
                replay_above=int(sum(replay > actual)))


def angular_resolution(electron, positive):
    """Bare pair comparison only. Increase the angular cutoff without changing the column."""
    terms = []
    for degree in (7, 8, 9):
        layer = environment(electron, 5, degree, 10)
        levels = Levels(layer)
        i = levels.first
        for j in (i-1, i-2, i-3):
            n = int(levels.e[i]-levels.e[j])
            raw = 2*np.sqrt(positive*(1-positive))*levels.spin[:, i, j]
            space = cycle_source.harmonic(layer.skin, n).source
            # Distance from the allowed range and the cost of repeating the raw drive.
            q = np.linalg.qr(space)[0]
            distance = np.linalg.norm(raw-q@(q.T@raw))
            energy = 0.
            if n <= 2*degree:
                rows = factor(layer, (), n)
                energy = np.linalg.norm(rows[:, :degree]@raw)**2
                require(distance > 1.e-7 and energy > 1.e-17, "resolved pair angular mismatch")
            else:
                require(distance < 1.e-12, "full allowed range above cutoff")
            terms.append(dict(degree=degree, frequency=n, negative=number(levels.e[j]),
                              distance=number(distance), energy=number(energy)))
    return dict(positive=positive, terms=terms, interacting_continuation=False)


def audit(electron, origin, history):
    layer = environment(electron, 5, 7, 10)
    levels = Levels(layer)
    rows = history["periods"]
    require(history["levels"] == array(levels.e) and history["channels"] == list(CHANNELS)
            and [r["turn"] for r in rows] == list(range(289, 433)), "level history")
    for rec, ampl in ((origin["late"]["restart"], history["initial_amplitudes"]),
                      (history["restart"], rows[-1]["amplitudes"])):
        require(np.linalg.norm(levels.amplitudes(loaded(layer, rec))-complex_array(ampl)) < 2.e-8,
                "restart amplitudes")
    weights = exchange_shear.coefficients(electron)
    maps = [Price(levels, weights, n) for n in FREQUENCIES]
    data = [[p.measure(r) for p in maps] for r in rows]
    for r in rows:
        shear = np.asarray([r["shear_two"], r["shear_four"]])
        cost = [abs((p.factor@complex_array(r["spectrum"][k])[:9])[-1]) for k, p in enumerate(maps[:2])]
        require(np.max(abs(np.sqrt(weights)*shear-cost)) < 1.e-9, "shear cross-check")
    threshold = (1+np.sqrt(1-(31/32)**2))/2
    return dict(summary=recurrence_joint.summary(layer, rows),
                last36=recurrence_joint.summary(layer, rows[-36:]),
                charge=recurrence_joint.charge_screen(layer, rows),
                protected=int(sum(r["ground"] > threshold+1.e-7 for r in rows)),
                weight_min=number(min(r["ground"] for r in rows)),
                all=aggregate(data, rows), late=aggregate(data[-36:], rows[-36:]),
                by_trip=data, population=population(levels, history),
                operator_residual=max(r["operator_residual"] for r in rows),
                population_residual=max(r["population_residual"] for r in rows),
                sustained_cycle_observed=False, infinite_charge_retention_proved=False)
