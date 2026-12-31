"""Initial signed weight response in the aligned mass and Coulomb chart."""
from fractions import Fraction as Q
from math import pi

from .gap_metric import fmt, require
from .parent_dipole import scales
from .recovery_joint import MAX_GAMMA, bounds as joint_bounds
from .recovery_scalar import inertia


def acceleration(mu, s, mean_a=1., variance=0., covariance=0., c=.25, j=.25, d=0.):
    """Conformal launch moments of docs/recovery_weights.md. Defaults are round."""
    require(abs(s) < 1 and mu > 0 and mean_a > 0, "initial scales")
    _, b, omega = scales(mu)
    h, ell = 16/15, 2/15
    v0 = b/(24*pi**2)
    return (1-s*s)*(4*variance-2*covariance-4*s*(h*v0*c)**2
                    -2*b*v0*(omega*h*(mean_a*c+s*d)+ell*j))


def bounds():
    """Rational enclosures for the nonlinear family, including its s derivative."""
    saved = joint_bounds()
    G, S, m = MAX_GAMMA, Q(".000061"), Q(".00045")
    lip = Q(saved["lipschitz_below"])
    require(saved["ball_u_minus_one_over_gamma"] == "1", "same conformal branch")
    # Partial s derivative of K,c,M,H at fixed conformal factor.
    source = (2+4*m*m+6*S*Q(".0031")+4*m*m/860000)/(1-G)**7
    U = 2*G*source/(24*(1-lip))
    require(U < Q(".17")*G, "implicit derivative")
    A, A1 = 2*G/(1-G)**3, 2*U/(1-G)**3
    # Use the variation from the spatially constant -x/W for the covariance.
    N = 6*G/(860000*(1-G)**7)
    N1 = (m*m*N+6*U/(860000*(1-G)**7))
    D, D1 = (1+A)*(2*N+4*A), A1*(2*N+4*A)+(1+A)*(2*N1+4*A1)
    L, L1 = 4*A*A+2*A*N, 8*A*A1+2*(A*N1+A1*N)
    lo, hi = (1-A)/4, (1+A)/4
    h, ell = Q(16, 15), Q(2, 15)
    b = 1-m*m
    v0, v1 = b/(24*Q(22, 7)**2), 1/(24*Q("3.14")**2)
    require(4/(4+m*m) > b and 0 < lo < hi, "beat and overlap")
    low = 2*b*v0*(b*h*((1-A)*lo-S*D)+ell*(1-A)*lo)-4*S*(h*v1*hi)**2-L
    high = 2*v1*(h*((1+A)*hi+S*D)+ell*(1+A)*hi)+4*S*(h*v1*hi)**2+L
    correction = L1+8*S*(h*v1)**2*hi*A1/4+2*v1*(
        h*(2*A1*hi+D+S*D1)+ell*2*A1*hi)
    slope = (1-S*S)*(4*(h*v0*lo)**2-correction)-2*S*high
    require((1-S*S)*low > Q(".0025") and high < Q(".0026")
            and slope > Q("4e-6"), "relative restoring sign")
    return {"abs_s_at_most": str(S), "gamma_closed": ["0", str(G)],
            "absolute_acceleration_open": ["-0.0026", "-0.0025"],
            "derivative_in_s_strictly_below": "-0.000004"}


def audit(restoration, induction, parent, finite, baseline):
    mu = float(induction["mu0"])
    W = inertia(mu, baseline)
    weights = restoration["results"]["weights"]
    require(induction["mu0"] == finite["results"]["screened"]["mu0"]
            and parent["results"]["antipodal"]["phase_on_both_deficits"] == "pi"
            and .00044 < mu < .00045 and 860000 < W < 880000
            and max(abs(float(x)) for x in weights["degree_minus_one_open_interval"]) < .000061,
            "same conformal family")
    old = weights["initial_acceleration"]
    slope = float(old["differential_acceleration_at_origin"])*(16/15)**2
    _, b, _ = scales(mu)
    require(abs(slope+(16*b/(15*24*pi**2))**2/4) < 1e-13, "same Gauss control")
    return {
        "scope": "initial projected doublet probabilities on the nonlinear turning family",
        "assumptions": ["aligned nonzero Higgs, common connection in Coulomb gauge",
                        "fixed spatial chart and half densities, unit lapse, no transverse data",
                        "neutral ratio 3:5, same uniform compensating scalar momentum"],
        "round_equal_weights_acceleration": fmt(acceleration(mu, 0.)),
        "round_derivative_at_equal_weights": fmt(slope),
        "nonlinear": bounds(), "initial_relative_restoring_sign": True,
        "equal_weights_stationary": False, "return_established": False,
        "winding_recovery_established": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
