"""Check signed energy, charge protection, interference and relative phase along the continuation."""
import numpy as np

from . import cycle_source, exchange_shear, recurrence_joint
from .exchange_budget import LOWER
from .exchange_levels import FREQUENCIES, CHANNELS
from .exchange_price import complex_array, population, Price
from .gap_metric import require
from .motion_live import Levels, GAPS
from .motion_mean import endpoint
from .motion_return import launch
from .organize_flow import number, array
from .recurrence_live import loaded, refine


def protection(energies, weights, live):
    """Motion between signs and motion within a sign make distinct energy contributions."""
    p = weights[:, energies > 0].sum(axis=1)
    plus = 2*weights@np.maximum(energies-6.5, 0.)
    minus = 2*weights@np.maximum(-energies-6.5, 0.)
    small = weights[:, energies == 7.5].ravel()
    ground = weights[:, energies == 6.5].ravel()
    free = 2*weights@energies
    require(np.max(abs(free-13*(2*p-weights.sum(axis=1))-plus+minus)) < 1.e-10,
            "signed energy split")
    lower = p-(plus+2*small)/4
    budget = p-(live+LOWER-26*p+13+minus+2*small)/4
    require(np.min(ground-lower) > -1.e-8 and np.min(lower-budget) > -1.e-7,
            "population lower bounds")
    return np.column_stack((p, plus, minus, small, ground, lower, budget, free, live))


def prices(maps, row, energies):
    # The interference term is signed and includes cross terms with the remainder.
    values = np.zeros(6)
    for k, m in enumerate(maps):
        total = m.factor@complex_array(row["spectrum"][k])[:9]
        parts = m.matrix*complex_array(row["resonant"][k])
        pos = parts[:, energies[m.j] > 0].sum(axis=1)
        neg = parts[:, energies[m.i] < 0].sum(axis=1)
        rest = total-pos-neg
        def cost(x):
            return np.vdot(x, x).real
        values += [cost(total), cost(pos), cost(neg), cost(rest),
                   2*np.vdot(pos, neg).real, 2*np.vdot(pos+neg, rest).real]
    require(abs(values[0]-sum(values[1:])) < 1.e-12, "interference ledger")
    return array(values)


def extended(levels, data):
    """Look at the two extra spatial components without adding their feedback."""
    rows = []
    high = levels.extended
    for k, n in enumerate(GAPS):
        space = cycle_source.harmonic(high.layer.skin, n).source
        q = np.linalg.qr(space)[0]
        projector = np.eye(high.layer.degree)-q@q.T
        c = np.array([complex_array(a["coherence"])[k] for a in data])
        source = np.array([complex_array(a["angular_extended"][k]) for a in data])
        y, em = np.split(source, 2, axis=1)
        direct = c[:, None]*high.spin[:, levels.first, levels.partners[k]]
        # Distances after a whole window keep the relative phases between flights.
        def measure(x):
            return np.linalg.norm(x@projector, axis=-1)
        rows.append(dict(frequency=n, isolated=number(measure(direct).mean()),
                         other_matter=number(measure(y-direct-em).mean()),
                         em=number(measure(em).mean()),
                         full_mean_distance=number(measure(y).mean()),
                         full_min_distance=number(measure(y).min()),
                         coherent_window_distance=number(measure(y.mean(axis=0))),
                         mean_product_size=number(abs(c).mean()),
                         window_product_size=number(abs(c.mean()))))
    return rows


def rotation(levels, c, rows):
    """Attribute the log change of each monitored product to its seven driving terms."""
    z = 2*c[:, levels.first, None].conj()*c[:, levels.partners]
    increments = np.array([[complex_array(x) for x in row["drift"]] for row in rows])
    dz = np.diff(z, axis=0)
    error = np.max(abs(dz-increments.sum(axis=1)))
    require(abs(z).min() > .01 and error < 1.e-6, "nondegenerate measured products")
    logstep = np.log(z[1:]/z[:-1])
    # Integral of dz/z on each straight endpoint chord. No within-trip winding is inferred.
    multiplier = np.divide(logstep, dz, out=1/z[:-1], where=abs(dz) > 1.e-15)
    channels = np.einsum("nkj,nj->kj", increments, multiplier)
    return dict(first=array(abs(z[0])), last=array(abs(z[-1])), minimum=array(abs(z).min(axis=0)),
                log_amplitude=array(logstep.real.sum(axis=0)), angle=array(logstep.imag.sum(axis=0)),
                max_phase_step=array(np.max(abs(logstep.imag), axis=0)),
                max_error=number(error), cumulative_error=number(
                    max(abs(logstep.sum(axis=0)-channels.sum(axis=0)))),
                amplitude_terms={k: array(col.real) for k, col in zip(CHANNELS, channels)},
                phase_terms={k: array(col.imag) for k, col in zip(CHANNELS, channels)})


def window(levels, c, rows, ledger):
    def values(key):
        return np.array([r[key] for r in rows])
    loss = values("contact")+values("shear")
    ground = values("ground_band")[:, 0]
    protection_min = max(0., min(np.sqrt(ground)-values("max_two_step_defect")))**2
    return dict(summary=recurrence_joint.summary(levels.layer, rows),
                losses=array([min(loss), loss.mean(), max(loss)]),
                cost=array(ledger.sum(axis=0)), sign_range=array([values("sign_band")[:, 0].min(),
                                                                 values("sign_band")[:, 2].max()]),
                sign_transfers=dict(zip(CHANNELS, array(values("sign_transfer").sum(axis=0)))),
                mean_contrast=number(values("contrast")[:, 1].mean()),
                mean_ground=number(values("ground_band")[:, 1].mean()),
                ground_estimate=number(protection_min),
                speed_min=number(min(values("speed")[:, 0])),
                field_norm=number(np.linalg.norm(values("geometric_mean").mean(axis=0))),
                high=extended(levels, rows), phase=rotation(levels, c, rows))


def audit(electron, origin, history):
    l = Levels(electron)
    layer = l.layer
    rows = history["periods"]
    require([r["turn"] for r in rows] == list(range(433, 865)) and
            history["restart"]["turns"] == 864 and history["levels"] == array(l.e)
            and history["channels"] == list(CHANNELS), "continuous motion record")
    c = np.array([complex_array(history["initial_amplitudes"])]+
                 [complex_array(r["amplitudes"]) for r in rows])
    for state, vector in ((origin["restart"], c[0]), (history["restart"], c[-1])):
        require(np.linalg.norm(l.amplitudes(loaded(layer, state))-vector) < 1.e-8,
                "saved motion endpoint")
    live = np.array([origin["periods"][-1]["live"]]+[r["live"] for r in rows])
    protect = protection(l.e, abs(c)**2, live)
    weights = exchange_shear.coefficients(electron)
    maps = [Price(l, weights, n) for n in FREQUENCIES]
    cost = np.array([prices(maps, row, l.e) for row in rows])
    full = window(l, c, rows, cost)
    signed = protect[-1, 0]-protect[0, 0]
    defect = abs(signed-sum(full["sign_transfers"].values()))
    require(defect < 1.e-6 and full["ground_estimate"] > .625, "current and overlap")

    def part(i, j):
        return window(l, c[i:j+1], rows[i:j], cost[i:j])
    return dict(through=full, blocks=[part(i, i+144) for i in range(0, len(rows), 144)],
                last36=part(len(rows)-36, len(rows)), charge=recurrence_joint.charge_screen(layer, rows),
                population=population(l, history), sign_defect=number(defect),
                sensitivity=sensitivity(l, history["restart"]),
                endpoints=[array(x) for x in protect], costs=[array(v) for v in cost],
                endpoint_names=["positive", "upper_excess", "lower_excess", "plus_7_5", "ground",
                                "level_floor", "budget_floor", "free", "live"],
                cost_names=["periodic", "positive", "negative", "other", "between_signs", "with_other"],
                inferred_limit=False, attraction_established=False)


def sensitivity(levels, saved):
    """A paired local error probe. Neither outgoing state replaces the restart."""
    layer = levels.layer
    m, size, n = layer.loop, layer.size, layer.n
    left, memory = endpoint(layer, saved, discrepancy=True)
    inherited = left.copy()
    # Preserve the exact rigid inventory in both probes.
    left[0] = 0.
    state = np.array(saved["state"])
    state[size:size+n] += left
    state[size+2*n:size+3*n] += memory
    a, x, _ = launch(levels, saved, 3.e-11)
    b, y, _ = launch(levels, dict(saved, state=state.tolist()), 3.e-11)
    # One step of defect transport is triangular. Increasing the sampling density
    # suppresses fresh error but does not remove the inherited Jordan term.
    def drift(next_state):
        stored, delayed = endpoint(layer, next_state, discrepancy=True)
        discrepancy = stored-inherited
        return dict(cells=next_state["model"]["cells"],
                    increment=number(max(abs(discrepancy))),
                    fresh_moment=number(max(abs(discrepancy-m.bulk@memory))),
                    fresh_memory=number(max(abs(delayed-memory))))
    residual = [drift(x)]
    refined = saved
    for _ in range(2):
        refined = refine(refined)
        _, fine, _ = launch(levels, refined, 3.e-11)
        residual.append(drift(fine))
    require(residual[-1]["fresh_moment"] < 1.e-10 and residual[-1]["fresh_memory"] < 1.e-9,
            "transport of inherited moment and memory errors")

    def loss(run):
        return sum(run[k][-1]-run[k][0] for k in ("cut", "shear"))
    change = np.array(y["state"][:size])-x["state"][:size]
    return dict(shift_difference=number(np.linalg.norm(m.a*(m.k.T@left))/m.scale),
                incoming_difference=number(np.sqrt(memory@m.q@memory)),
                charge_difference=number(np.max(abs(a["contrast"]-b["contrast"]))),
                field_probe_difference=number(np.max(abs(a["signal"]-b["signal"]))),
                column_difference=number(np.linalg.norm(levels.amplitudes(change))),
                mixing_difference=number(abs(loss(a)-loss(b))), control_loss=number(loss(a)),
                propagation=residual, predicted_increment=number(max(abs(m.bulk@memory))),
                independent_controls_only=True)
