"""Threading by the existing continuous parent, distinct from the electric occupation."""
import numpy as np
from scipy.special import eval_legendre, eval_jacobi
from .circulation_streams import response
from .directional_vertices import coefficients, frames
from .gap_metric import require


def disagreement(x):
    """Uniform optical paths seeing different oriented windings for the two axes."""
    p = np.sqrt(1-x)/2
    return p, 1-p


def quadrants(flux, level, eps=0., nodes=40):
    """Energy by signs of L1,L2. Each complete ray has both winding numbers."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    t, s = np.meshgrid((x+1)/2, (x+1)/2)
    weight = np.outer(w, w)*t/8
    def population(i, j):
        a, b = i*t*s, j*t*(1-s)
        return np.sum(weight*(level-flux.signed(a, b)+eps*eval_legendre(14, a+b)))
    return np.array([[population(i, j) for j in (1, -1)] for i in (1, -1)])


def static_change(y, nodes=28):
    """All ten sky moments of the hidden perturbation at one point."""
    from .selection_rays import sky
    (r, u, v), w = sky(nodes)
    p = np.sqrt(y)*u+np.sqrt(1-y)*v
    values = np.stack([np.ones_like(p), r, u, v, r*r, r*u, r*v, u*u, u*v, v*v])
    return values@(w*eval_legendre(14, p))


def response_change(a, nodes=32):
    """Test the entire wider joint clock, rotation and shape response, per unit change."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    p, m = np.meshgrid(x, x)
    weight = (4*eval_legendre(14, p)+7.5*p*eval_jacobi(13, 1, 1, p))*np.outer(w, w)/4
    labels, norms, _ = frames(a, 4)
    arr = coefficients(p, m, labels, norms, 3)
    result = []
    for i in range(arr.shape[-2]):
        k = 2*(i+1)
        v = arr[..., i, :].reshape(p.size, -1)
        result.append(2*k*k*(v.T*weight.ravel())@v)
    return np.array(result)


def audit(a, old):
    gamma = a.lam/3
    level = 1.5/gamma
    # Only rebuild stationary coefficients, absent from the archived stream summary.
    flux = response(a, gamma)[3]
    require(abs(flux.bath-old["signed_distribution_ceiling"]) < .001 and
            level-flux.bath > 20, "original and perturbed parent intensities")
    base = quadrants(flux, level)
    require(np.max(abs(base-quadrants(flux, level, nodes=54))) < 1.e-8 and
            abs(base.sum()-old["mean_parent_energy"]) < 1.e-6, "quadrant integral")
    signed = np.sum(base[:, 0]-base[:, 1])
    variation = quadrants(flux, level, 20)-base
    require(abs(np.trace(variation)-20*33/32768) < 1.e-9 and
            abs(variation.sum()) < 1.e-9, "winding changes at fixed total")
    require(max(np.max(abs(static_change(y))) for y in np.linspace(0, 1, 17)) < 1.e-12 and
            np.max(abs(response_change(a))) < 1.e-10, "unchanged projected response")
    return dict(energy_by_signs_plus_then_minus=base.round(9).tolist(),
                total=round(float(base.sum()), 9), linked_disagreement=round(float(np.trace(base)), 9),
                weighted_fraction=round(float(np.trace(base)/base.sum()), 10),
                signed_child_winding=round(float(signed), 10),
                hidden_degree=14, alternative_amplitude=20,
                disagreement_change=round(float(np.trace(variation)), 10),
                lower_intensity_above=round(float(level-flux.bath-20)-1.e-5, 6),
                projection_check_per_unit_below=1.e-10,
                interpretation="geometric ray links on reference circles, no material trapping assumed")
