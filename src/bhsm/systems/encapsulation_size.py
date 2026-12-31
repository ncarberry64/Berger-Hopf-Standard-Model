"""Uniform change of size with all flight ages on the reflecting central tube."""
from math import pi, sqrt

import numpy as np
from scipy.optimize import brentq

from .forward_tube import flight, sky
from .gap_metric import require


def age_functions(mu, side, delay, age, omega):
    """Mean, ramp, second primitive and the centered undamped mode of one flight."""
    x = age/delay
    half = omega*delay/2
    jump = 8*side*mu
    mean = jump/delay
    ramp = jump*(.5-x)
    second = jump*delay*(1/12-.5*x*(1-x))
    mode = mean*np.exp(1j*half*(1-2*x))/np.sinc(half/pi)
    return mean, ramp, second, mode-mean


def flights(order):
    """Integrals of functions of the flight time with weight mu cubed on each side."""
    mu, u, v, weights = sky(order)
    _, inside, outside = flight(.5, mu, u, v)
    measure = mu**3*weights
    return [(measure, item[0]) for item in (inside, outside)]


def dispersion(branches, load, rate, *, oscillatory):
    """Real dispersion below the first return frequency or along the growth axis."""
    if rate == 0.:
        return 16*load*sum(np.sum(w/t) for w, t in branches)-4.
    fn = np.tan if oscillatory else np.tanh
    wall = (-1 if oscillatory else 1)*rate**2-4.
    return wall+8*load*rate*sum(np.sum(w/fn(rate*t/2)) for w, t in branches)


def characterize(branches, load, static):
    """Unit displacement at rest. Use the archived static coefficient for the size load."""
    k = load*static-4
    require(load > 0 and abs(k) > 1.e-7, "use the analytic formula at the size threshold")
    w = brentq(lambda z: dispersion(branches, load, z, oscillatory=k > 0), 0., 2.)
    row = dict(intensity_per_tension=load, stiffness=k, bounded=k > 0,
               growth_rate=None, angular_frequency=None)
    if k < 0:
        row.update(growth_rate=w)
        return row
    # Integrate the even and odd parts of the centered mode over age analytically.
    even, odd = 0., 0.
    for measure, delay in branches:
        h = w*delay/2
        ratio = .5/np.sinc(h/pi)**2
        sinc = np.sinc(2*h/pi)
        even += np.sum(16*measure/delay*(ratio*(1+sinc)-1))
        odd += np.sum(16*measure/delay*ratio*(1-sinc))
    norm = k+load*even
    error = abs(norm-(w*w+load*odd))
    require(even > 0 and odd > 0 and error < 1.e-6, "equal norms of size quadratures")
    row.update(angular_frequency=w, mean_size=load*static/k, persistent_cosine=-4/norm,
               unprepared_upper_bound=1+8/k, even_norm_squared=even, odd_norm_squared=odd,
               min_incoming_norm_squared=static+(k/load)**2/even,
               incoming_even_coefficient=-k/(load*even), mode_norm_error=error)
    return row


def audit(prior):
    """Reuse the saved central stiffness and test the three existing optical loads."""
    tube = prior["results"]["tube"]
    central = tube["controls"]["central"]
    require(central["y"] == .5 and central["required_per_tension"][0] == 4.,
            "central size comparison")
    static = central["uniform"][tube["columns"].index("size")]
    loads = [row["intensity_per_tension"] for row in tube["isotropic_growth"]]
    require(static > 8/pi and loads == [1., 4., 16.], "preserve the saved launch comparisons")
    coarse, fine = flights(64), flights(128)
    rows = []
    for load in loads:
        a, b = [characterize(branches, load, static) for branches in (coarse, fine)]
        error = max(abs(a[key]-b[key]) for key in a if a[key] is not None)
        require(error < 1.e-7, "return frequency and age projection refinement")
        rows.append(dict(**b, max_refinement=error))
    critical = 4/static
    return dict(status="conditional linear size response on a fixed optical sphere",
                assumptions=["central reflecting tube, both sides, uniform intensity",
                             "continuous flight directions, all returns, no new source",
                             "unit size displacement, zero speed and no initial sky perturbation",
                             "separate minimum incoming preparation for return of size and speed"],
                static_coefficient=static, critical_intensity_per_tension=critical,
                critical_unit_acceleration=4/(1+critical*pi/6), cases=rows,
                formation_preparation_derived=False, encapsulation_proved=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
