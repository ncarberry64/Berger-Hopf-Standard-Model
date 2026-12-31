"""Simultaneous Cartan, scalar and conformal constraint on the turning slice.

The inequalities concern the continuum. Numerical zonal coefficients are for
display and independent cross-checks only. See docs/recovery_joint.md.
"""
from fractions import Fraction as Q
from math import hypot

import numpy as np

from .gap_metric import fmt, require
from .induction_winding import data
from .parent_dipole import scales
from .recovery_scalar import launch, inertia

MIN_GAMMA = Q(2, 10**10)
MAX_GAMMA = Q(5, 10**6)
WEAK_MAX = Q(5, 10**11)


def source(mu, s, W):
    state = launch(mu, s, W)
    M = 4*mu*state["z"]
    return (state["matter_energy"]-M, 4*state["longitudinal"]/3, M, state["scalar_kinetic"])


def conformal(mu, s, W, gamma, terms=10):
    """Sample the exact nonlinear equation in even zonal harmonics.

    u=1+gamma*f. Evaluate the nonlinear remainder as a polynomial in f,
    avoiding subtraction of nearly equal values at weak coupling.
    """
    require(terms >= 3 and 0 <= gamma <= float(MAX_GAMMA), "zonal control")
    K, c, M, H = source(mu, s, W)
    n = 4*terms+3
    theta = np.pi*np.arange(1, n+1)/(n+1)
    t = np.cos(theta)
    order = 2*np.arange(terms)
    harmonics = np.sin(np.outer(theta, order+1))/np.sin(theta[:, None])
    project = (2/(n+1)*np.sin(theta)**2)*harmonics.T
    eig = 8*(order*(order+2)-3)
    coeff = np.zeros(terms)
    for _ in range(8):
        f = harmonics@coeff
        y = gamma*f
        u = 1+y
        nonlinear = 6*gamma*f*f*(10+y*(10+y*(5+y)))
        rhs = nonlinear+2*((K+c*(1-t*t))/u**3+M/u+H/u**7)
        coeff = (project@rhs)/eig
    # Each unnormalized even U_l equals l+1 at the pole.
    pole = coeff@(order+1)
    pole_second = -coeff@((order+1)*order*(order+2))/3
    return float(pole), float(pole_second)


def curvature(mu, block, W, gamma, direction=1., terms=10):
    """Coefficient of time squared in the critical *initial* weight.

    direction = 2*(axis dot unit ray)^2 - 1. Only the launch is solved.
    """
    require(block in (0, 1) and -1 <= direction <= 1, "rest block and ray")
    s = data(mu, 0.)[("lower", "upper")[block]]
    f, f2 = conformal(mu, s, W, gamma, terms)
    y = gamma*f
    u = 1+y
    da = -y*(2+y)/u**2
    a, a2 = 1+da, -2*gamma*f2/u**3
    nu = -launch(mu, s, W)["phase_rate"]/(2*u**6)
    spin = 1-2*block
    omega = scales(mu)[2]
    r, q = [-(hypot(k, mu)-spin*mu)/k for k in (1.5, 2.5)]
    speed = a*omega-nu*(r-q)
    term = da*a*omega+nu*(1-2*a)*(r-q)+nu*nu*(r/1.5-q/2.5)
    displacement = -(1-s*s)*(spin*mu*term-a2*speed*direction*(r-q)/2)
    return dict(s=s, pole_u_minus_one=y, pole_u_second=gamma*f2,
                aligned_frequency_offset=nu, angular_speed=speed, critical_s_second_order=displacement)


def bounds():
    """Outward and inward sign bounds independent of numerical quadrature."""
    G, small, weak = MAX_GAMMA, MIN_GAMMA, WEAK_MAX
    a, b = Q(".00044"), Q(".00045")
    mu_slope = Q(4, 15)
    smax = Q(".000061")
    require(mu_slope*b/(2-2*b) < smax, "launch edges")
    # For f=(u-1)/gamma, bound the fixed-point ball by one. The source
    # excluding the explicit 2 gamma has norm at most 8.01.
    c = Q(".0031")
    require(Q(16, 15)*8/(9*32*Q("3.14")**2) < c, "two longitudinal fields")
    # At character weight 2^l the norm of 1-t^2 is 3/4+4/4.
    require(8+2*smax+2*b*b+7*c/4+Q(2, 860000) < Q("8.01"), "energy envelope")
    lip = (120*(1+G)**3+14*Q("8.01")/(1-G)**8)*G/24
    remainder = 60*(1+G)**3+14*Q("8.01")/(1-G)**8
    require(lip < Q(".00005") and remainder < 174
            and (2*Q("8.01")+G*remainder)/24 < 1, "continuum contraction")
    # At a pole, the first response is -energy/12-3c/80 and c/10
    # for the value and angular second derivative, respectively.
    lo = (8-2*smax)/12-174*G/24
    hi = Q("8.01")/12+3*c/80+174*G/24
    require(lo*(2-G)/(1+G)**2 > Q("1.32")
            and hi*(2+G)/(1-G)**2 < Q("1.35")
            and 2*(c/10+174*G/15)/(1-G)**3 < Q(".0008"), "pole derivatives")
    coeff = Q("1.00001")
    vmax, vmin = Q("1.2e-6"), Q("1.12e-6")
    require(1+Q("1.35")*G < coeff and 1/(860000*(1-G)**6) < vmax
            and (1-b*b)/(880000*(1+G)**6) > vmin, "rotation and ruler bounds")
    dmax, dmin = Q(".000121"), Q(".000117")
    require(mu_slope*b+b*b < dmax and mu_slope*a-b*b > dmin
            and (1+b)*(Q(2, 3)+Q(2, 5)) < Q("1.1"), "rest ratio differences")
    rate = Q("1.0001")
    require(coeff+vmax*dmax < rate and 4/(4+b*b) > Q(".999"), "speed")
    adverse = vmax*(2*coeff-1)*dmax+Q("1.1")*vmax**2
    anisotropic = Q(".0008")*rate*dmax/2
    outward = (1-smax**2)*(a*(Q("1.32")*Q(".999")-adverse/small)-anisotropic)
    inward = (1-smax**2)*(a*(vmin*dmin-Q("1.35")*coeff*weak-Q("1.1")*vmax**2)
                           -anisotropic*weak)
    require(outward > Q(".00024") and inward > Q("2e-14"), "uniform and weak signs")
    # Convert the analytic solution to the band budget, including the
    # gradient connection and the local angular speed of the scalar.
    amp = Q(".67")
    require((2*Q("8.01")+G*remainder)/24 < amp, "weighted conformal amplitude")
    # Nonconstant coefficients of u-1, bounded in the weighted norm.
    tail = (2*c+G*remainder)/40
    # sum n*weighted_band <= 2 times the nonconstant character norm.
    grad = 2*2*tail/(1-G)**3
    size = 2*amp/(1-G)**3
    hamiltonian = G*(Q("4.5")*size+3*grad)+vmax
    maxwell = G*3*(size+grad)
    require(hamiltonian < Q(".000032") and maxwell < Q(".000021"), "initial band budgets")
    return {
        "nonlinear_initial_Dirac_budget_below": ".000032",
        "nonlinear_initial_Maxwell_metric_budget_below": ".000021",
        "ball_u_minus_one_over_gamma": "1", "lipschitz_below": ".00005",
        "outward_gamma_range_closed": ["2e-10", "5e-6"],
        "outward_second_order_per_gamma_above": ".00024",
        "weak_gamma_range_closed": ["0", "5e-11"],
        "weak_upper_edge_second_order_below": "-2e-14",
        "physical_gamma_selected": False,
    }


def audit(restoration, induction, parent, finite, baseline):
    mu = float(induction["mu0"])
    W = inertia(mu, baseline)
    require(.00044 < mu < .00045 and 860000 < W < 880000
            and induction["mu0"] == finite["results"]["screened"]["mu0"]
            and parent["results"]["antipodal"]["phase_on_both_deficits"] == "pi",
            "same mass and neutral inputs")
    rows = {}
    for gamma in (0., float(WEAK_MAX), float(MIN_GAMMA), 1.e-8, float(MAX_GAMMA)):
        pair = []
        for block in (0, 1):
            sector = [curvature(mu, block, W, gamma, ray) for ray in (-1, 1)]
            require(fmt(sector[0]["s"]) == restoration["results"]["weights"][
                "degree_minus_one_open_interval"][block], "launch endpoint")
            pair.append([fmt(r["critical_s_second_order"]) for r in sector])
        rows[fmt(gamma)] = pair
    return {
        "scope": "same half-density and neutral momentum, nonlinear turning constraint, local smooth evolution",
        "assumptions": ["positive homogeneous reference energy plus cosmological term fixed in the constraint",
                        "zero extrinsic curvature, zero transverse launch data, dependent charge reversals",
                        "local neutral kinetic ratio 3:5, pressure carried by the same fields",
                        "common smooth development near both endpoints and nonzero Higgs amplitude"],
        "continuum": bounds(), "zonal_examples_lower_upper_by_equatorial_axial_ray": rows,
        "all_directions_tested_analytically": True,
        "uniform_local_retention_in_outward_regime_conditional": True,
        "explicit_duration_for_entire_open_weight_window": None,
        "same_state_full_recovery_established": False,
        "higher_dimensional_material_solved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
