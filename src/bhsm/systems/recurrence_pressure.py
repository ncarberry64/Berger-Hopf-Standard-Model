"""Exact visible diagonal pressure modes and the mean balance on a return."""
import numpy as np

from .gap_metric import require
from .organize_flow import array, environment, number
from .preparation_waves import Waves
from .recirc_loop import T


AGE = np.array([2., 4.])
WEIGHTS = np.array([8/21, 4/21])
MEAN = np.array([44/5, 8., 1688/35, 48.])


def matrix():
    """Stiffness of the two scaled diagonal strains and two ray moments."""
    m = np.diag([44/5, 244/5, 4., 16.])
    m[1, 2:] = m[2:, 1] = AGE*np.sqrt(WEIGHTS)
    return m


def project(a, velocity, moment):
    """Extract y and ydot, allowing batches of original four-strain histories."""
    a, v, h = (np.asarray(z, dtype=float) for z in (a, velocity, moment))
    require(a.shape == v.shape and a.shape[-1:] == (4,) and h.shape == (*a.shape[:-1], 12)
            and all(np.isfinite(x).all() for x in (a, v, h)), "tensor state layout")
    require(np.all(abs(h[..., [0, 2]]) < 1.e-10), "zero diagonal orbit means")
    y = np.concatenate((a[..., ::2], h[..., [3, 5]]/(AGE*np.sqrt(WEIGHTS))), axis=-1)
    dy = np.concatenate((v[..., ::2], h[..., [4, 6]]/np.sqrt(WEIGHTS)), axis=-1)
    return y, dy


def endpoint(state):
    """Use the final TT and work blocks of a preparation_history state."""
    z = np.asarray(state)
    require(z.ndim > 0 and z.shape[-1] >= 37, "saved tensor blocks")
    return project(z[..., -37:-33], z[..., -33:-29], z[..., -29:-17])


def repeat_cost(y_start, v_start, y_end, v_end):
    """Squared energy norm divided by two, relative to a one-flight periodic response."""
    w2, basis = np.linalg.eigh(matrix())
    dy = (np.asarray(y_end) - np.asarray(y_start)) @ basis
    dv = (np.asarray(v_end) - np.asarray(v_start)) @ basis
    require(dy.shape == dv.shape == (4,) and np.isfinite(dy+dv).all(), "one flight")
    return float(np.sum((dv**2 + w2*dy**2)/(8*np.sin(T*np.sqrt(w2)/2)**2)))


def mean_endpoint(v_start, v_end, duration=T):
    """Right side of D mean(a) + sqrt(gamma) mean(P) for diagonal strains."""
    require(np.isfinite(duration) and duration > 0, "positive window")
    delta = (np.asarray(v_end) - np.asarray(v_start))/duration
    require(delta.shape == (4,) and np.isfinite(delta).all(), "projected velocities")
    return np.array([-delta[0], -delta[1] + delta[2:] @ (np.sqrt(WEIGHTS)/AGE)])


def audit(electron):
    """Check reduction against retained vertices, with no charged state evolution."""
    w = Waves(environment(electron, 5, 5, 7))
    mobile = (abs(w.rot).sum(axis=0) > 0) | (w.split > 0)
    free = w.k*mobile[:, None]
    d = np.diag(w.freq2) - free.T @ w.bulk @ free
    require(np.max(abs(d-np.diag(MEAN))) < 1.e-10, "mean tensor balance")
    # Columns of the initial-data identity test every projected linear equation.
    a, v, h = np.split(np.eye(20), [4, 8], axis=1)
    h[:, [0, 2]] = 0.
    dh = -(h + a @ w.gk.T) @ w.rot.T
    acc = -a*w.freq2 - h @ w.k
    y, dy = project(a, v, h)
    rate, acceleration = project(v, acc, dh)
    require(np.max(abs(rate-dy)) < 1.e-10
            and np.max(abs(acceleration+y @ matrix())) < 1.e-10, "diagonal projection")
    poly = [35, -2408, 36240, -108032]
    require(all(int(np.polyval(poly, i)) % 11 for i in range(11)), "irreducible cubic")
    omega = np.sqrt(np.linalg.eigvalsh(matrix()))
    gaps = 2*abs(np.sin(omega*T/2))
    require(.033 < min(gaps) < .034, "distinct one-flight phases")
    return dict(
        status="conditional recurrence for given diagonal pressure and mean material balance",
        assumptions=["Two transparent diagonal strains with zero ray orbit means",
                     "Two reflected shear strains, partial angular reflection and positive inertia",
                     "Optical flight 2 pi, projected tensor pressure without subtraction"],
        mean_stiffness=array(MEAN), pressure_scale=number(w.scale),
        diagonal_weights=array(WEIGHTS), visible_frequencies=array(omega),
        one_flight_phase_distances=array(gaps), cubic_coefficients=poly,
        zero_degree_two_strain_harmonics_on_one_flight=[2, 4],
        one_flight_pressure_restricted=False, one_flight_visible_state_unique=True,
        transparent_modes_damped=False, mean_nonrigid_layer_displacement_on_repeat=0.,
        instantaneous_pressure_balance_implied=False, physical_prediction=False,
        empirical_reference=None, relative_error=None,
    )
