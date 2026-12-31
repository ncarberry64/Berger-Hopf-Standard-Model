"""Which instantaneous observations imply a locally recovered charged column?"""
import numpy as np

from .equilibrium_memory import parts
from .exchange_levels import Levels
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_waves import Waves
from .response_projection import vertex


def cut(response, state):
    """Same pressure, magnetic and angular matrices used by the coupled flow."""
    l = response.layer
    r = l.r
    x = state[:l.size]
    left, right, _, _, speed, strain, *_ = parts(l, state)
    d = Waves(l).scale*strain
    src = l.sources(x)
    a, b = l.shifted(src[2], left, right, speed)
    lv = Levels(l)
    u, v, p, _ = r.unpack(x)
    h = lv.p@(np.diag(lv.e)+lv.channels(src, p, a, b, d).sum(axis=0))@lv.p.T
    mixed = lv.p@lv.mixed@lv.p.T
    stress = (lv.p@lv.direct@lv.p.T)+np.einsum("j,ijkl->ikl", p, mixed)
    # The two highest bare magnetic matrices vanish. All mixed strain
    # contributions to the magnetic force are in the bare current span.
    basis = r.p[:25].reshape(25, -1)
    extra = mixed.reshape(-1, basis.shape[1])
    weights = np.linalg.lstsq(basis.T, extra.T, rcond=None)[0]
    require(np.max(abs(basis.T@weights-extra.T)) < 1.e-10 and np.max(abs(r.p[25:])) < 1.e-10,
            "retained magnetic span")
    exchange = np.array([vertex(r.a, k) for k in range(0, 26, 2)])
    probes = np.concatenate((np.eye(r.size)[None], r.v, -r.p[:25], l.spin, stress,
                             exchange, r.base[None]))
    probes = (probes+probes.transpose(0, 2, 1))/2
    h = (h+h.T)/2
    require(probes.shape == (64, 42, 42), "same moving basis")
    rates = 1j*(h@probes[14:39]-probes[14:39]@h)
    return u+1j*v, probes, rates, h


def row_matrix(c, operators):
    """Real derivative rows for fixed Hermitian bilinears, individually normalized."""
    z = operators@c
    m = 2*np.column_stack((z.real, z.imag))
    norms = np.linalg.norm(m, axis=1)
    require(min(norms) > 1.e-13, "observable gradient")
    return m/norms[:, None]


def rank_data(c, probes, rates):
    """Gauge-invariant rank with and without the first bare current rates."""
    read = row_matrix(c, probes)
    slope = row_matrix(c, rates)
    first = np.vstack((read, slope[:19]))
    all_rows = np.vstack((read, slope))
    phase_error = np.linalg.norm(all_rows@np.r_[-c.imag, c.real])
    s, u, v = (np.linalg.svd(m, compute_uv=False) for m in (read, first, all_rows))
    require(phase_error < 1.e-12 and s[-1] > 1.e-6 and u[-1] > 1.e-8
            and v[-2] > 1.e-7 and v[-1] < 1.e-12, "one phase after derivative data")
    return dict(instantaneous_rank=64, additional_real_directions=19,
                augmented_rank=83, first_rate_count=19, least_snapshot=s[-1],
                least_augmented=u[-1], condition_augmented=u[0]/u[-1],
                least_all_rates=v[-2], condition_all_rates=v[0]/v[-2])


def instantaneous(response, state, x):
    """First-order column and field equations with fixed sky and material variables."""
    l = response.layer
    left, right, _, _, speed, strain, *_ = parts(l, state)
    d = Waves(l).scale*strain
    src = l.sources(x)
    a, b = l.shifted(src[2], left, right, speed)
    load, flow = response.stress.evaluate(x, d)
    dx = l.rate(x, src, (a-b)/l.unit)+flow
    return np.concatenate((*src, load, a, b)), dx, load


def forward_difference(response, state):
    """Original minus conjugated radial coefficients, both with forward equations."""
    l = response.layer
    r = l.r
    w = Waves(l)
    d = w.scale*parts(l, state)[5]
    x = state[:l.size].copy()
    mirror = x.copy()
    mirror[r.size:2*r.size] *= -1
    z, dx, _ = instantaneous(response, state, x)
    alt, dy, _ = instantaneous(response, state, mirror)
    require(np.array_equal(z, alt) and np.array_equal(dx[2*r.size:], dy[2*r.size:]),
            "equal fields and pressure at the cut")
    require(np.array_equal(dx[:r.size], -dy[:r.size])
            and np.array_equal(dx[r.size:2*r.size], dy[r.size:2*r.size]), "opposite row rates")
    # The non-column terms in the derivatives cancel. Double the column term.
    direction = np.zeros_like(x)
    direction[:2*r.size] = 2*dx[:2*r.size]
    h = 1.e-20
    src, change, force = instantaneous(response, state, x+1j*h*direction)
    charge = src[:len(r.scalar)].imag/h
    current = src[len(r.scalar):len(r.scalar)+r.a.field_order].imag/h
    momentum_second = change[-r.a.field_order:].imag/h
    field_third = momentum_second+(d@response.stress.w.reshape(4, -1)).reshape(
        r.a.field_order, r.a.field_order)@momentum_second
    load_rate = force.imag/h
    return dict(charge_rate_norm=np.linalg.norm(charge), bare_rate=current,
                pressure_rate=load_rate, potential_third=field_third,
                strain_third=-w.scale*load_rate)


def bracket(response, state):
    """Differentiate the pressure vector along each of its own Hamiltonian fields."""
    r = response.layer.r
    x = state[:response.layer.size]
    flows = np.array([response.stress.evaluate(x, e)[1] for e in np.eye(4)])
    h = 1.e-20
    projected = np.column_stack([response.stress.evaluate(x+1j*h*v, np.zeros(4))[0].imag/h
                                 for v in flows])
    c = x[:r.size]+1j*x[r.size:2*r.size]
    matter = flows[:, :r.size]+1j*flows[:, r.size:2*r.size]
    horizontal = matter-np.outer(matter@c.conj()/(c.conj()@c), c)
    mag = flows[:, 2*r.size:2*r.size+r.a.field_order]
    return projected, np.vstack((horizontal.T.real, horizontal.T.imag)), mag.T


def pressure_rotation(response, state):
    """Parent strain-rate coupling at second order in elapsed time per scaled rate."""
    pressure, matter, magnetic = bracket(response, state)
    require(np.linalg.norm(pressure+pressure.T) < 1.e-10, "pressure brackets")
    result = {}
    for key, matrix in (("load", pressure), ("column", matter), ("potential", magnetic)):
        singular = np.linalg.svd(matrix, compute_uv=False)
        require(min(singular) > 1.e-4, "all four parent directions drive "+key)
        result[key+"_singular"] = singular.tolist()
    result["bracket"] = ((pressure-pressure.T)/2).tolist()
    result["scale"] = Waves(response.layer).scale
    return result


def audit(electron, start):
    """One cut per trial, with no earlier trajectory recalculation."""
    require(start["turns"] == 1158 and start["original_case"] == "e", "moving cut at 1158")
    cases = {}
    for key in ("e", "mu", "tau"):
        trial = start["trials"][key]
        spec = trial["model"]
        require(trial["turns"] == 1158 and spec["degree"] == 7 and spec["winding"] == 5
                and spec["strains"] and spec["radial_order"] == 10, "retained moving model")
        response = model(electron, spec["mu"])
        state = np.array(trial["state"])
        c, probes, rates, _ = cut(response, state)
        rank = rank_data(c, probes, rates)
        q = forward_difference(response, state)
        current = q["bare_rate"]
        require(max(abs(current[:25]-2*(c.conj()@rates@c).real)) < 1.e-9,
                "magnetic current commutator")
        require(min(np.linalg.norm(q[name]) for name in
                    ("pressure_rate", "potential_third", "strain_third")) > 1.e-10,
                "disturbance visible in pressure, field and shape")
        cases[key] = dict(**rank, pressure_rotation=pressure_rotation(response, state),
                          charge_rate_norm=q["charge_rate_norm"],
                          hopf_current_rate=np.sqrt(2.)*current[0],
                          pressure_rate=q["pressure_rate"].tolist(),
                          magnetic_potential_third_norm=np.linalg.norm(q["potential_third"]),
                          strain_third_norm=np.linalg.norm(q["strain_third"]))
    return dict(status="conditional local reconstruction and conjugate contrast",
                assumptions=["one normalized pure optical column, including the reflected deficit",
                             "same mass, moving parent and incoming trace at trip 1158",
                             "numerical rank in fixed coordinates, rates of frozen bare current probes",
                             "response accelerations per unit scaled strain rate",
                             "conjugate comparison is a second preparation only"],
                cases=cases, physical_prediction=False, empirical_reference=None, relative_error=None)
