"""Compress the two charged spatial multipliers on the retained optical meridian."""
from math import sqrt

import numpy as np
from scipy.linalg import block_diag
from scipy.special import eval_legendre

from .encapsulation_flight import rows
from .gap_metric import require
from .parent_stationary_energy import model


def compress(a, h):
    """One spatial multiplier on the two spin components, before the LR exchange."""
    w = a.w*np.asarray(h)
    return block_diag(*(u.T@(w[:, None]*u) for u in (a.u, a.d)))


def profile(a, k):
    """Real, reflection-even Legendre scalar with unit norm in dy."""
    require(isinstance(k, (int, np.integer)) and k >= 0 and k % 2 == 0, "even degree")
    require(2*len(a.y) > a.n+2*a.order+k, "profile quadrature")
    return sqrt(2*k+1)*eval_legendre(k, 2*a.y-1)


def vertex(a, k):
    """Full row exchange in the original column coordinates, including both spins."""
    h = profile(a, k)
    g = np.eye(a.m) if k == 0 else compress(a, h)
    return np.kron([[0., 1.], [1., 0.]], (g+g.T)/2)


def hopf(a):
    """Bare matter current on the constant Hopf one-form in the retained frame."""
    spin = np.where(np.arange(a.m) <= a.order, 1., -1.)
    return np.diag(np.r_[spin, -spin])


def readings(c, ops, current):
    """Pair energy derivative and immediate current derivative per unit kick area."""
    s = 2*(c.conj()@ops@c).real
    j = (2j*(c.conj()@(ops@current-current@ops)@c)).real
    return np.array([s, j])


def outside(a, k, c):
    """Squared mode amplitude lost by compressing before forming the quadratic contact."""
    h = profile(a, k)
    require(2*len(a.y) > a.n+2*a.order+2*k, "squared profile quadrature")
    ideal = np.kron(np.eye(2), compress(a, h*h))
    v = vertex(a, k)
    total = np.vdot(c, ideal@c).real
    lost = total-np.linalg.norm(v@c)**2
    require(total > 0 and lost >= -1.e-11, "positive contact loss")
    return dict(full=float(total), missing=float(lost))


def rank_check(matrix, columns):
    """SVD after normalizing each observable separately. Do not select a profile."""
    m = matrix[:, columns]
    m = m/np.linalg.norm(m, axis=1, keepdims=True)
    singular = np.linalg.svd(m, compute_uv=False)
    require(singular[-1] > 1.e-3, "resolved independent optical directions")
    return dict(rank=len(singular), least_singular=float(singular[-1]))


def audit(electron, family, trials):
    """Test the information in spatial perturbations on three saved preparations."""
    keys = ("e", "mu", "tau")
    weights = (float(family["e_tau"]), float(family["mu_tau"]), 1.)
    require(family["slots"] == [[0, 0], [5, 2], [9, 3]] and 0 < weights[0] < weights[1] < 1,
            "charged family labels")
    xt = trials["tau"]["model"]["mu"]
    layer = model(electron, xt).layer
    a = layer.r.a
    maximum = a.n+2*a.order
    degrees = list(range(0, maximum+1, 2))
    require(maximum == 25 and a.n == 5 and len(degrees) == 13, "saved meridian")
    op = np.array([vertex(a, k) for k in degrees])
    current = hopf(a)
    smallest = np.linalg.svd(op.reshape(len(degrees), -1), compute_uv=False)[-1]
    require(smallest > 1.3 and np.linalg.norm(vertex(a, 26)) < 1.e-10,
            "linear projection boundary")
    rows_by_family, matrix = {}, []
    for key, t in zip(keys, weights, strict=True):
        z = trials[key]
        m = z["model"]
        require(z["turns"] == 1156 and m["winding"] == a.n and m["radial_order"] == a.order
                and abs(m["mu"]-xt*t) < 1.e-12 and m["degree"] == 7 and m["strains"],
                "trip 1156 and unmodified geometry")
        c = np.concatenate(rows(layer, np.asarray(z["state"])))
        require(abs(np.linalg.norm(c)-1) < 1.e-7, "occupied column")
        y = readings(c, op, current)
        matrix.append(np.kron([1., t], y))
        rows_by_family[key] = dict(tree_weight=t, current=float(2*np.vdot(c, current@c).real),
                                   source=y[0].tolist(), current_slope=y[1].tolist(),
                                   degree_two=outside(a, 2, c), degree_26=outside(a, 26, c))
    joint = np.vstack(matrix)
    ranks = {str(k): rank_check(joint, np.r_[0:k, 13:13+k]) for k in (1, 2, 3, 13)}
    full = joint/np.linalg.norm(joint, axis=1, keepdims=True)
    _, _, right = np.linalg.svd(full[::2], full_matrices=False)
    hidden = full[1::2]@(np.eye(full.shape[1])-right.T@right)
    require(min(np.linalg.norm(hidden, axis=1)) > .15, "independent current variations")
    return dict(status="conditional local multiplier projection at trip 1156",
                assumptions=["saved independent optical preparations, one reflected pair per state",
                             "real, axisymmetric, reflection-even LR multipliers",
                             "profiles unselected, equal coefficient norm in rescaled coordinates",
                             "bare matter Hopf current at contact, no pole or Pauli identification"],
                degrees=degrees, family_order=list(keys), readings=rows_by_family,
                both_channels_by_mode_count=ranks, one_channel_six_modes=rank_check(joint, slice(6)),
                current_fraction_orthogonal_to_all_sources=np.linalg.norm(hidden, axis=1).tolist(),
                spatial_rank=len(op), first_invisible_degree=26,
                physical_profile_selected=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
