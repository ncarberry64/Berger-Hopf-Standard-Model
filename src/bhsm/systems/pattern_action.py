"""Resolve the transverse field into profile pairs in the moving optical sector."""
import numpy as np

from .equilibrium_memory import parts
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_waves import Waves
from .response_projection import profile


def rotation(a):
    """Rows u,v rotate adjacent Jacobi coefficients into two real polarizations."""
    n = a.field_order
    require(n % 2 == 1 and n > 2, "whole coexact pairs")
    transform = np.eye(n)
    k = np.arange(2, n, 2)
    for j in k:
        b, c = np.sqrt(np.array([j, j+1])/(2*j+1))
        transform[j-1:j+1, j-1:j+1] = [[b, c], [-c, b]]
        direct = np.sqrt(2)*a.p.T@(a.w*a.y*profile(a, int(j)))
        require(np.max(abs(direct-transform[j-1])) < 1.e-10, "Hopf carrier projection")
    gamma = np.sqrt(k*(k+1))
    stiffness = (transform*(4*np.arange(1, n+1)**2))@transform.T
    require(np.max(abs(transform@transform.T-np.eye(n))) < 1.e-12
            and np.max(abs(stiffness[k-1, k]-4*gamma)) < 1.e-10
            and np.max(abs(stiffness[k, k]-4*gamma**2)) < 1.e-10
            and np.max(abs(stiffness[k-1, k-1]-4*(gamma**2+1))) < 1.e-10,
            "paired Maxwell generator")
    return transform, k, stiffness


def field_jet(response, cut):
    """Canonical field data and rates with constraint, material and stress terms."""
    l = response.layer
    r = l.r
    require(cut["turns"] == 1158 and cut["model"]["degree"] == l.degree
            and cut["model"]["mu"] == r.a.mu and cut["model"]["winding"] == r.a.n
            and cut["model"]["radial_order"] == r.a.order and cut["model"]["strains"],
            "trip 1158 moving sector")
    z = np.asarray(cut["state"])
    x = z[:l.size]
    left, right, _, _, velocity, strain, *_ = parts(l, z)
    src = l.sources(x)
    first, second = l.shifted(src[2], left, right, velocity)
    shift = (first-second)/l.unit
    flow = response.stress.evaluate(x, Waves(l).scale*strain)[1]
    p, w = r.unpack(x)[2:]
    dp, dw = r.unpack(l.rate(x, src, shift)+flow)[2:]
    cross = np.einsum("j,jkl->kl", shift, l.cross)
    direct = r.a.lam*src[1]
    angular = -r.a.lam*(cross.T@src[0])/2
    material, stress = r.unpack(flow)[2:]
    require(np.linalg.norm(dw+r.omega2*p-direct-angular-stress) < 1.e-12
            and np.linalg.norm(dp-w-material) < 1.e-12, "resolved Maxwell source")
    return np.stack((p, w, dp, dw, direct, angular, stress))


def project(jet, basis):
    """Measure information lost by tracking only the 13 exchange-visible Hopf lifts."""
    transform, k, h = basis
    # Multiply by sqrt(2) to use unit global one-forms.
    p, w, dp, dw, j, shift, stress = np.sqrt(2)*jet@transform.T
    u = k-1
    g = j+shift+stress
    residual = g[u]-dw[u]-h[u, u]*p[u]
    recovered = residual/h[u, k]
    require(np.max(abs(recovered-p[k])) < 1.e-12, "companion from carrier momentum rate")
    norm = p@p
    energy = p@h@p
    # Minimize magnetic energy of the difference, allowing arbitrary carrier strengths.
    weighted = h[k, k]-h[k, u]**2/h[u, u]
    best = np.sum(weighted[:-1]*p[k[:-1]]**2)+p[-2:]@h[-2:, -2:]@p[-2:]
    require(norm > 0 and 0 <= best <= energy*(1+1.e-12), "finite transverse budget")
    return dict(potential_companion_fraction=(p[k]@p[k])/norm,
                minimum_magnetic_error_fraction=best/energy,
                magnetic_norm_squared=energy,
                momentum_rate_residual_norm=np.linalg.norm(residual),
                degree_two=dict(carrier=p[1], companion=p[2], rate=dp[1], momentum=w[1],
                                momentum_rate=dw[1], direct=j[1], angular=shift[1], stress=stress[1],
                                from_carrier=-h[1, 1]*p[1], from_companion=-h[1, 2]*p[2]),
                companion_norm_by_pair=np.abs(p[k]).tolist())


def audit(electron, start):
    """Reuse the six free cuts. No new propagation or fitted channel strength."""
    require(start["turns"] == 1158 and start["original_case"] == "e", "unforced restart")
    trials = {}
    for key in ("e", "mu", "tau"):
        cut = start["trials"][key]
        response = model(electron, cut["model"]["mu"])
        basis = rotation(response.layer.r.a)
        require(len(basis[1]) == 13, "retained pairs")
        pair = field_jet(response, cut)
        blank = field_jet(response, start["empty"][key])
        require(np.linalg.norm(blank[4:6]) == 0, "no empty charge")
        trials[key] = {name: project(jet, basis) for name, jet in
                       (("occupied", pair), ("empty", blank), ("difference", pair-blank))}
    return dict(status="conditional coexact motion at trip 1158",
                assumptions=["axisymmetric reflected optical fields in the saved radial basis",
                             "carrier is the Hopf projection of the transverse potential",
                             "error uses the free spatial curl norm, no scalar field assignment"],
                paired_degrees=basis[1].tolist(), cases=trials, physical_prediction=False,
                spatial_scalar_response_selected=False, empirical_reference=None, relative_error=None)
