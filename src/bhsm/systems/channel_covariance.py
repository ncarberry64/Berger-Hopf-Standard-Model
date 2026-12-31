"""Finite covariance contrast in the retarded scalar bilinear on a common optical cut."""
import numpy as np

from .encapsulation_stationary import split
from .equilibrium_memory import parts
from .exchange_levels import Levels
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_waves import Waves


X = np.array([[0., 1.], [1., 0.]])
Y = np.array([[0., -1j], [1j, 0.]])
Z = np.diag([1., -1.])


def fields(electron, restart):
    """Read the actual electron's instantaneous Hamiltonian without advancing it."""
    spec = restart["model"]
    require(restart["turns"] == 1154 and spec["winding"] == 5 and spec["strains"],
            "trip 1154 moving meridian")
    layer = model(electron, spec["mu"], spec["degree"], spec["radial_order"]).layer
    require(spec["scale"] == layer.loop.scale and spec["mass"] == layer.mass,
            "same moving parent")
    state = np.asarray(restart["state"])
    left, right, _, _, velocity, strain, *_ = parts(layer, state)
    state = state[:layer.size]
    src = layer.sources(state)
    first, second = layer.shifted(src[2], left, right, velocity)
    potential = layer.r.unpack(state)[2]
    levels = Levels(layer)
    channels = levels.channels(src, potential, first, second, Waves(layer).scale*strain)
    common, odd = split(np.diag(levels.e)+channels.sum(axis=0), spec["mu"])
    free = levels.e[:len(odd)]
    require(sum(free == 6.5) == sum(free == -7.5) == 1, "two spatial projectors")
    signed = np.diag((free == 6.5).astype(float)-(free == -7.5).astype(float))
    return common, odd, signed


def weights(family):
    """A null direction of both charge-channel source rows, in e, mu, tau order."""
    require(family["slots"] == [[0, 0], [5, 2], [9, 3]], "retained slot order")
    e, m = float(family["e_tau"]), float(family["mu_tau"])
    require(0 < e < m < 1, "ordered internal weights")
    t = np.array([e, m, 1.])
    r = np.array([1-m, e-1, m-e])
    return t, r, (m-e)*(1-e)*(1-m)


def occupied(r, sign):
    """Two pure occupations on one signed spatial column. CAR partners count once."""
    require(abs(r) <= 1 and sign in (-1, 1), "valid two-level rotation")
    base = np.eye(2)+sign*np.sqrt(1-r*r)*Z
    return (base+sign*r*Y)/2, (base-sign*r*Y)/2


def comm(a, b):
    return a@b-b@a


def direct(common, odd, signed, t, r, x_tau, odd_rate=None):
    """Compute the short-delay coefficients by nested matrix commutators."""
    n = len(odd)
    probe = np.kron(X, np.eye(n))
    h0 = np.kron(np.eye(2), common)+np.kron(Z, odd)
    # A time-dependent common field commutes with the identity-profile probe.
    hdot = np.kron(Z, odd_rate) if odd_rate is not None else np.zeros_like(h0)
    jac = np.zeros((2, 2, 2), dtype=complex)
    initial = np.zeros((2, 2*n, 2*n), dtype=complex)
    rate = np.zeros_like(initial)
    for weight, coeff in zip(t, r, strict=True):
        h = h0+x_tau*weight*probe
        delta = coeff*np.kron(Y, signed)
        v = np.array([1., weight])
        initial += v[:, None, None]*delta
        rate -= 1j*v[:, None, None]*comm(h, delta)
        first = 1j*comm(h, probe)
        second = .5j*(comm(hdot, probe)+comm(h, first))
        for k, b in enumerate((first, second)):
            # -i Tr(Delta N [B(d), B(0)]) in the complex charged block.
            jac[k] -= 1j*np.trace(delta@comm(b, probe))*np.outer(v, v)
    require(np.linalg.norm(initial) < 1.e-11 and np.linalg.norm(rate[0]) < 1.e-11
            and np.linalg.norm(rate[1, :n, n:]) < 1.e-11
            and np.linalg.norm(rate[1, n:, :n]) < 1.e-11, "same aggregate source data")
    require(np.linalg.norm(jac.imag) < 1.e-11, "real retarded contrast")
    return jac.real


def audit(electron, family, restart, x_tau):
    """A conditional response witness. No comparison masses or covariance fit."""
    t, r, area = weights(family)
    require(x_tau > 0 and abs(x_tau*t[0]-restart["model"]["mu"]) < 1.e-14,
            "original electron history")
    v, d, signed = fields(electron, restart)
    for coeff in r:
        for sign in (-1, 1):
            for p in occupied(coeff, sign):
                require(np.linalg.norm(p@p-p) < 1.e-13 and np.linalg.norm(p-p.T.conj()) < 1.e-13
                        and abs(p.trace()-1) < 1.e-13, "pure finite occupation")
    drive = np.trace(d@signed)
    factor = 8*x_tau*drive*area
    expected = factor*np.array([[0., 1.], [1., t.sum()]])
    linear, quadratic = direct(v, d, signed, t, r, x_tau)
    require(np.linalg.norm(linear) < 1.e-11 and np.linalg.norm(quadratic-expected) < 1.e-10
            and np.linalg.det(quadratic) < 0, "indefinite finite channel contrast")
    return dict(status="conditional finite covariance contrast in a scalar bilinear",
                assumptions=["common moving electron background at the original cut",
                             "real identity spatial probe on the retained trial space",
                             "finite pure charge-preserving rotations with the CAR partner implicit",
                             "no field relaxation or finite renormalization of an absolute propagator"],
                turn=restart["turns"], free_labels=[6.5, -7.5],
                family_order=["e", "mu", "tau"], family_contrast=r.tolist(),
                channel_order=["auxiliary", "intrinsic divided by tau Yukawa"],
                signed_spatial_trace=round(float(drive), 11),
                family_second_moment=round(float(area), 13),
                delay_linear=[[0., 0.], [0., 0.]],
                delay_quadratic=expected.round(10).tolist(),
                direct_absolute_error_below=1.e-10, covariance_selected=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
