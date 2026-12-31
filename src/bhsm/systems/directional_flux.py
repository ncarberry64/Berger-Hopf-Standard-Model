"""Localized outgoing and returning disturbance work on the fixed optical characteristics."""
import numpy as np
from .directional_vertices import coefficients, intensity
from .gap_metric import require


def dual(model, p, m):
    """Spatial coupling times the minimum-range inverse for each ray frequency."""
    a = coefficients(p, m, model.labels, model.norms, model.rx)
    return np.concatenate([a[..., k//2-1, :]@np.linalg.pinv(model.C[:, model.k == k]).T
                           for k in model.blocks], axis=-1)


def ray_weight(model, p, m):
    u, v = (p+m)/2, (p-m)/2
    f, a, b = intensity(model.p.flux, 1.5/model.p.gamma, u, v)
    return f, 4*f+u*a+v*b


def crossing_forms(model, cut, nodes=48):
    """One-way quadratic work flux through y=cut in normalized optical measure."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    vr = (x[:, None]+1)/2
    phi = np.arange(4*nodes)*np.pi/(2*nodes)
    tangent = np.sqrt(1-vr**2)
    u = np.sqrt(cut)*tangent*np.cos(phi)
    v = np.sqrt(1-cut)*tangent*np.sin(phi)
    p, m = u+v, u-v
    # Outward for the child y>cut means decreasing y and positive sin(2 theta).
    area = 2*np.sqrt(cut*(1-cut))
    theta = .5*np.arctan2(area*vr, 2*cut-1-p*m)
    a = dual(model, p, m)
    _, z = ray_weight(model, p, m)
    angle = theta[..., None]*model.k
    terms = np.concatenate((a*model.k2*np.cos(angle), -a*model.k*np.sin(angle)), axis=-1)
    terms = terms.reshape(-1, 2*len(model.k))
    # 2Z (a dot state)^2, with sky dcos(theta)/2 and the hemisphere substitution.
    weight = (area*vr*w[:, None]*z/(2*len(phi))).ravel()
    outward = (terms.T*weight)@terms
    flip = np.r_[np.ones(len(model.k)), -np.ones(len(model.k))]
    return outward, outward*np.outer(flip, flip)


def crossings(model, history, cut=.75):
    a, b = crossing_forms(model, cut)
    x = np.column_stack([history["ray"], history["ray_rate"]])
    return np.array([np.sum((x@mat)*x, axis=1) for mat in (a, b)])


def free_return(model, r, v, cut=.75):
    """Test post-drive transport alone, starting with the recorded ray data."""
    t = np.pi*np.arange(64)/64
    c, s = np.cos(t[:, None]*model.k), np.sin(t[:, None]*model.k)
    path = dict(ray=c*r+s*v/model.k, ray_rate=c*v-s*r*model.k)
    flux = crossings(model, path, cut)
    return np.pi*flux.mean(axis=1)


def intensity_margin(model, cap=.55, n=448):
    """Grid and interpolation check on the recovered distribution, conditional on ray energy."""
    x = np.cos(np.pi*np.arange(n+1)/n)
    lower, upper = np.inf, -np.inf
    for offset in range(0, len(x), 12):
        p, m = np.meshgrid(x, x[offset:offset+12])
        f, z = ray_weight(model, p, m)
        a = dual(model, p, m)
        test = f*f-8*cap*z*z*np.sum(a*a*model.k2, axis=-1)
        lower = min(lower, test.min())
        upper = max(upper, abs(test).max())
    # Trigonometric degree bound on each coordinate including the squared orbit terms.
    j = max([2, model.rx]+[s for s, _ in model.labels])
    flux = model.p.flux
    require(max(2*flux.even.degree(), 1+2*flux.odd.degree(), 2+2*flux.cross.degree()) <= 34,
            "angular profile degree")
    loss = ((72+2*j)*np.pi/(2*n))**2
    require(loss < 1 and lower > upper*loss/(1-loss), "ray intensity comparison")
    return float(lower-upper*loss/(1-loss))
