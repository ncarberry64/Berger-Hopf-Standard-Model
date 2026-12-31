"""Power required by resonant angular sources in the finite optical model."""
import numpy as np

from .cycle_source import symbol_modes
from .gap_metric import require
from .organize_flow import environment, number
from .recirc_loop import T


def transfer(layer, eps=.25, *, n=2):
    """Exact periodic first-plane map from normalized field to current and contact gap."""
    require(0 < eps < 1, "partial reflection")
    m, skin = layer.loop, layer.skin
    q = 1-2*eps
    k = symbol_modes(m)
    require(isinstance(n, int) and n > 0 and -n in k, "positive resonant frequency")
    res = k[-n]
    gap = 1j*n*T*res/(1-q)
    impulse = (1-q)*skin.u.T@m.q@gap/(T*layer.mass)
    v = (skin.k2[:, None]*skin.c-1j*n*impulse)/(n*n-skin.k2)[:, None]
    reg = {p: -p*a/(n+p) for p, a in k.items() if p != -n}
    end = skin.u@v+q*gap-sum(reg.values())
    moment = res.conj().T@m.q@(end+.5j*n*T*res)
    for p, term in reg.items():
        moment += k[p].conj().T@m.q@(term-n*res/(n+p))
    mapping = np.diag(1/m.a)-moment-layer.mass*skin.c.T@v
    loss = (1-q*q)*gap.conj().T@m.q@gap
    power = 1j*n*T*(mapping-mapping.conj().T)
    require(np.max(abs(loss-power)) < 1.e-10 and np.linalg.eigvalsh(loss)[0] > -1.e-11
            and np.linalg.matrix_rank(loss, tol=1.e-10) == layer.degree+1-n//2,
            "energy at resonant contact")
    field = np.linalg.inv(mapping)/layer.unit
    cost = field.conj().T@loss@field
    return dict(cost=cost, field=field, gap=gap, end=end, regular=reg,
                velocity=v, moment=moment, mapping=mapping)


def sharp(cost):
    """Smallest one-flight energy at unit leading source coefficient."""
    unit = np.eye(len(cost))[0]
    optimal = np.linalg.solve(cost, unit)
    return float(1/optimal[0].real), optimal/optimal[0]


def harmonic(samples, n=2):
    """Positive time harmonic, including both endpoints of one flight."""
    from scipy.integrate import simpson
    t = np.linspace(0., T, len(samples))
    phase = np.exp(-1j*n*t).reshape((-1,)+(1,)*(np.ndim(samples)-1))
    return simpson(samples*phase, axis=0, dx=1/(len(samples)-1))


def audit(electron, record):
    runs = record["results"]["flow"]["runs"]
    by_degree = {}
    for degree in (3, 5, 7, 9):
        layer = environment(electron, 5, degree, 10)
        data = transfer(layer)
        cost = data["cost"]
        minimum, profile = sharp(cost)
        require(np.linalg.norm(profile.imag) < 1.e-10, "real optimal spatial ratio")
        by_degree[str(degree)] = dict(sharp=number(minimum), leading_alone=number(cost[0, 0].real),
                                      profile=[number(x) for x in profile.real])
    comparisons = {}
    for key, run in runs.items():
        raw = np.array(run["trace"]["current"])
        alpha = by_degree[str(run["degree"])]["sharp"]
        samples = raw[:-1].reshape(-1, 64)
        coeff = np.fft.rfft(samples, axis=1)/64
        fundamental = abs(coeff[:, 2])
        variance = samples.var(axis=1)
        comparisons[key] = dict(
            coefficient=[number(v) for v in fundamental],
            variance_fraction=[number(v) for v in 2*fundamental**2/variance],
            sustained_cost=[number(v) for v in alpha*fundamental**2],
            observed_contact=[p["contact_loss"] for p in run["periods"]])
    return dict(angular_degree=by_degree, saved=comparisons, steady_cost_is_transient_bound=False)
