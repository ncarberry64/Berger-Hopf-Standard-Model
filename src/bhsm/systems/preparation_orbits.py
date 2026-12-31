"""Necessary angular inventories and incident work on a finite optical parent."""
import numpy as np
from scipy.special import eval_legendre

from .binding_contact import constants
from .gap_metric import require


J = np.arange(1, 4)
BETA = (J+1)/((2*J+1)*(2*J+3))
READ = np.array([-8/15, 8*np.sqrt(1.5)/35, 16/(35*np.sqrt(2))])
WEIGHT = READ/((J+1)**2/3-BETA)
# Fixed dual tests. These are mathematical witnesses, not parameters in a trajectory.
PROFILE = np.array([.010, .006, .006])/np.sqrt((J+1)/2)
RIGID = .005


def orbit(v, u):
    """Orbit means in the psi direction on the unit optical cylinder."""
    p, m = v+u, v-u
    return np.array([np.sqrt((j+1)/2)*(eval_legendre(j, p)*eval_legendre(j+1, m)
                                       +eval_legendre(j+1, p)*eval_legendre(j, m)) for j in J])


def penalty(c, direction):
    """Conservative analytic upper bound on the dual penalty for the rigid launch."""
    require(1421 < c < 1422, "same isotropic level")
    angle = np.asarray(direction)
    require(angle.shape == (3,), "three readout moments")
    peak = abs(RIGID)+np.sqrt(2*(J+1))@abs(angle)
    require(peak < .1, "positive dual weight and convergent series")
    variance = RIGID**2/6+BETA@angle**2
    entropy = (3/32)*(300/1421**2)/(1-.022**2)
    inverse = (6+15*peak**2/(1-2*peak**2))*variance
    return 1422*(4*entropy+inverse)/3


def dual_gain(c, target, direction):
    """Lower bound on optical work for matching the indicated linear combination."""
    return 5*RIGID+np.asarray(direction)@target-penalty(c, direction)


def numerical_gain(c, target, direction, order):
    """Check the majorants directly, using the unexpanded positive integrands."""
    x, w = np.polynomial.legendre.leggauss(order)
    p, m = np.meshgrid(x, x)
    v, u = (p+m)/2, (p-m)/2
    delta = 30*(v-u)/c
    g = RIGID*v+np.einsum("i,ijk->jk", direction, orbit(v, u))
    require(max(abs(delta.ravel())) < .022 and max(abs(g.ravel())) < .1, "optical bounds")
    residual = (4*np.expm1(.75*np.log1p(delta))-np.expm1(-3*np.log1p(-g)))/3
    return 5*RIGID+np.asarray(direction)@target+c*np.sum(residual*np.outer(w, w))/4


def audit(electron, prior, returning):
    """Read the two existing inventories. No return trajectories are replayed."""
    c = 4.5/constants(electron)[1]
    old = returning["results"]["mean"]["initial"]
    pair = prior["results"]["origin"]
    target = np.array(pair["contributions"]["total"]["first_plane"][1:4])
    require(np.max(abs(target+np.array(pair["initial_sky"][1:4]))) < 1.e-8,
            "first-plane sign and second-plane reflection")
    require(abs(old["j_psi"]-5) < 1.e-9 and old["absolute_j_psi"] < c/3-5,
            "signed and unsigned inventory")
    response = WEIGHT@target/(4*c)
    control = -.020*WEIGHT
    selected = []
    for direction in (PROFILE, control):
        lower = dual_gain(c, target, direction)
        estimate = numerical_gain(c, target, direction, 36)
        require(lower < estimate and abs(estimate-numerical_gain(c, target, direction, 48)) < 1.e-10,
                "dual penalty and refinement")
        selected.append(dict(coefficients=np.round(direction, 12).tolist(),
                             conservative_lower=round(float(lower), 10),
                             quadrature_value=round(float(estimate), 10)))
    limits = [(penalty(c, s*.013*WEIGHT)-5*RIGID)/(.013*4*c) for s in (-1, 1)]
    require(selected[0]["conservative_lower"] > .035 and selected[1]["conservative_lower"] > .018,
            "positive work required")
    require(max(limits) < .000359 < abs(response), "no net work bound")
    return dict(
        status="necessary optical endpoint tests, no reachability claim",
        assumptions=["initial rigid intensity C+30(v-u), same reference optical endpoints",
                     "positive homogeneous Hamiltonian transport preserving p_psi",
                     "conservative reciprocal intensity splitting at a psi-invariant face"],
        rigid_energy=round(float(c), 10), rigid_absolute_j_psi=round(float(c/3), 10),
        inherited_absolute_j_psi=old["absolute_j_psi"],
        inherited_absolute_deficit=round(float(c/3-old["absolute_j_psi"]), 10),
        inherited_second_moments=target.tolist(), profile_work=selected[0],
        readout_work=selected[1], inherited_readout_part=round(float(response), 12),
        zero_work_abs_readout_part_below=.000359,
        optical_work_is_cut_loss=False, physical_prediction=False,
        empirical_reference=None, relative_error=None)
