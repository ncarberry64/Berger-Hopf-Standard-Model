"""Independent spatial and clock factors with an exactly occupied spatial kernel."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from .binding_contact import EDGE, constants, radial, ramp, slope
from .gap_metric import require


def solve(beta, edge=EDGE, tolerance=1.e-10):
    """At launch the spatial factor is one. Determine the lapse from Gauss and normalization."""
    b = 3*edge/4

    def trajectory(h):
        def rhs(y, z):
            v = ramp(np.clip((y-b)/(edge-b), 0., 1.))
            return [-np.exp(z[1]), v*z[0]/(beta*radial(y))]

        def segment(lo, hi, x):
            sol = solve_ivp(rhs, (lo, hi), x, method="DOP853", dense_output=True,
                            rtol=tolerance, atol=tolerance/100)
            require(sol.success, "independent clock integration")
            return sol.sol

        layer = segment(.5, edge, [0., h])
        return layer, segment(edge, b, layer(edge))

    def remainder(h):
        mass, log_density = trajectory(h)[1](b)
        return mass+b*np.exp(log_density)-.5

    center = brentq(remainder, 0., 1., xtol=1.e-13)
    return trajectory(center)


def outer(y, time, rho, beta, edge=EDGE):
    """Move a small spatial load only in the flat outer part of each tube."""
    b = 3*edge/4
    u = y/b
    amp = rho*b/(64*beta)
    m = .5*amp*(1-np.cos(time))
    s = 1+m*(1-u)**4
    grad = -4*m*(1-u)**3/b
    rate = -2*amp*np.sin(time)*(1-u)**3/b
    lap = 4*(1-2*y)*grad+radial(y)*12*m*(1-u)**2/b**2
    return s, rho-beta*lap, beta*radial(y)*rate


def audit(electron):
    mu, lam = constants(electron)
    beta, a = mu/lam, EDGE
    b = 3*a/4
    layer, collar = solve(beta)
    refined = solve(beta, tolerance=1.e-12)
    q = 2*layer(a)[0]
    rho = np.exp(collar(b)[1])
    require(abs(q-2*refined[0](a)[0]) < 1.e-8 and .14 < rho < .15 and q > .99,
            "clock solution")
    y = (a+b)/2
    mass, u = collar(y)
    g = .5*np.exp(u)+mass*slope(.5)/(a-b)
    grad2 = (.5*mass/beta)**2/radial(y)
    null_average = 2+2*((np.exp(u)-g)/beta+grad2)/3
    amp = rho*b/(64*beta)
    stress = 9/(2*lam)
    # |Delta f| <= (16/b)*(1+4/9), with f=(1-y/b)^4 in the outer patch.
    frac = (1+4/9)/4
    curvature_floor = 3-2*frac*rho/beta
    # max sqrt(u)*(1-u)^3 at 1/7 is less than 1/4.
    speed = amp*beta/(np.sqrt(b)*(1-frac))
    ceiling = 4*beta*radial(a)/(1-2*a)
    require(curvature_floor > 2. and null_average < -500. and speed < .001 and ceiling < .08,
            "positive constraint density but failed null test")
    return dict(status="conditional comparison separating lengths and clock rates",
                assumptions=["zero shift, independent conformal spatial scale and lapse",
                             "held Hopf contact, fixed rest ray and static optical light speed",
                             "unit spatial scale at launch, forward outer pressure perturbation",
                             "null ceiling assumes static unit spatial scale throughout each tube"],
                clean_charge=round(q, 9), central_density=round(np.exp(layer(.5)[1]), 9),
                outer_density=round(rho, 9), outer_scale_change=round(amp, 10),
                normal_stress_outer=[round(v, 7) for v in (stress, stress/(1+amp)**4, stress)],
                compensation_speed_upper=round(speed, 10),
                scaled_einstein_density_lower=round(curvature_floor, 8),
                scaled_mean_null_contraction_mid_collar=round(null_average, 6),
                static_null_charge_ceiling=round(ceiling, 10),
                integrated_absolute_charge_lower=round(6/lam, 8),
                parent_pressure_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
