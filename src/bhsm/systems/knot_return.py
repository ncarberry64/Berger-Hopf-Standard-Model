"""Poloidal return current complementary to the detached azimuthal calculation."""
from math import isfinite

import numpy as np
from scipy.special import eval_jacobi, roots_legendre

from .gap_metric import require
from .knot_current import P0, angle


def forcing(x, core):
    """Radial and polar coefficients of G after removing spin times spatial hand."""
    f, df = np.array([angle(float(t), core) for t in x]).T
    sn = np.where(x < core, np.sin(2*f), 0.)
    return df+sn/x, -sn/x-df*np.cos(2*f)+4*x*sn/(1-x*x)


def basis(x, count):
    """Use a regular factor so the current and exterior field match at the rim."""
    x = np.asarray(x, dtype=float)[:, None]
    n = np.arange(count)
    V = eval_jacobi(n, 5, 4, 2*x-1)
    dV = np.zeros_like(V)
    dV[:, 1:] = (n[1:]+10)*eval_jacobi(n[1:]-1, 6, 5, 2*x-1)
    return V, dV


def solve(core, gain, count=36):
    """Galerkin solution for y=x²(1−x²)^5 v, signed hand factored out."""
    require(.1 <= core <= .9 and isfinite(gain) and 0 < gain <= 10 and 4 <= count <= 128,
            "invalid comparison")
    t, wt = roots_legendre(2*count+40)
    x = np.concatenate([core*(1+t)/2, core+(1-core)*(1+t)/2])
    weights = np.concatenate([core*wt/2, (1-core)*wt/2])
    V, dV = basis(x, count)
    p = P0*(1-x*x)**4
    shape = x*x*(1-x*x)**5
    derivative = 2*x*(1-x*x)**4*(1-6*x*x)
    gr, gt = forcing(x, core)
    op = (V.T*(weights*shape*(34*x*x/P0+gain*shape)))@V
    op += (dV.T*(weights*shape**2/p))@dV
    load = gain*(V.T@(weights*(shape*gr-x*gt*derivative))
                 -dV.T@(weights*x*gt*shape))
    coeff = np.linalg.solve(op, load)
    norm = float(coeff@op@coeff)
    require(norm > 0 and abs(norm-coeff@load) < 1.e-11*norm, "positive weak form")
    return coeff, norm


def field(x, coeff):
    """Return y and y' determining the toroidal field and both current components."""
    x = np.asarray(x, dtype=float)
    V, dV = basis(x, len(coeff))
    shape = x*x*(1-x*x)**5
    derivative = 2*x*(1-x*x)**4*(1-6*x*x)
    return shape*(V@coeff), derivative*(V@coeff)+shape*(dV@coeff)


def audit():
    rows = {}
    for n in (18, 36, 72):
        coeff, energy = solve(.5, .1, n)
        mid = field([.5], coeff)[0][0]
        rows[str(n)] = {"positive_quadratic_form": format(energy, ".8g"),
                        "signed_y_at_half": format(mid, ".8g")}
    return {
        "status": "poloidal weak solve for the same prescribed upper spinor and constant denominator",
        "inputs": {"core_over_R": "1/2", "gain": "1/10", "spin_times_hand": 1},
        "basis_sizes": rows,
        "boundary_values": ["0", "0"], "current_divergence": "0 by stream function",
        "no_exterior_toroidal_field": True, "measured_reference": None, "relative_error": None,
        "remaining": "scalar Gauss law, upper Dirac equation, boundary support, stability",
    }
