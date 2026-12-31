"""Two specular meridians in the optical comparison, including all single hits."""
from math import atan2, pi, sqrt

import numpy as np

from .gap_metric import require


def reflect(y, energy, momentum, omega):
    """One phi-normal collision. Use 1-y and the psi momentum for the other face."""
    require(0 < y < 1 and energy > 0 and y*omega**2 < 1, "timelike angular face")
    require(momentum**2 <= y*energy**2, "angular light cone")
    kick = -2*(momentum-energy*y*omega)/(1-y*omega**2)
    return energy+omega*kick, momentum+kick


def outward(u, v, lower, upper):
    """Uniform initial angular phases, one outward leg, radially clipped fixed planes."""
    require(0 <= lower < upper <= 1, "accessible interval")
    require(u*v != 0 and abs(u)+abs(v) < 1, "nondegenerate path")
    span = sqrt((1-(u+v)**2)*(1-(u-v)**2))
    high = (1+u*u-v*v+span)/2
    low = u*u/high

    def sweeps(y):
        if y <= low:
            return np.zeros(2)
        if y >= high:
            return np.full(2, .5)
        p, q = sqrt(y-low), sqrt(high-y)
        return np.array([atan2(sqrt(high)*p, sqrt(low)*q),
                         atan2(sqrt(1-high)*p, sqrt(1-low)*q)])/pi

    a, b = sweeps(upper)-sweeps(lower)
    return np.array([(1-a)*(1-b), a*(1-b), b*(1-a), a*b])


def density(flux, y, order=24):
    """Rigid phi change per unit aperture width after the first outward passage."""
    x, w = np.polynomial.legendre.leggauss(order)
    t = (1+x)/2
    values = flux.odd(np.asarray(y)[..., None]*t**2)
    return np.sqrt(y)*(values@(w*t**3/2))


def rigid(flux, lower, upper, order=28):
    """Integrate both angular impulses, removing the square root at each pole."""
    require(0 <= lower < upper <= 1, "aperture width")
    x, w = np.polynomial.legendre.leggauss(order)

    def integral(a, b):
        t = sqrt(a)+(x+1)*(sqrt(b)-sqrt(a))/2
        return (sqrt(b)-sqrt(a))*(w@(t*density(flux, t*t, order)))

    return np.array([integral(lower, upper), -integral(1-upper, 1-lower)])


def audit(flux, interval=(.176369817873, .712731941473)):
    """The old angular band is also tried here as a spatial width, purely as a control."""
    n = 4096
    angles = np.linspace(0, pi/2, n+1)
    require(flux.odd.degree() <= 20, "polynomial quadrature order")
    row = density(flux, np.sin(angles)**2)+density(flux, np.cos(angles)**2)
    slope = 2*(sum(abs(flux.odd.coef))/4+sum(abs(flux.odd.deriv().coef))/6)
    require(min(row)-slope*pi/(4*n) > 2.30, "common aperture torque")
    full = rigid(flux, 0, 1)
    sample = rigid(flux, *interval)
    require(max(abs(full-[5., -5.])) < 1.e-8, "full aperture normalization")
    require(max(abs(sample-rigid(flux, *interval, 40))) < 1.e-10, "aperture refinement")
    controls = []
    for u, v in [(.25, .25), (.3, .2), (.06, .75)]:
        p = outward(u, v, *interval)
        require(min(p) >= 0 and abs(sum(p)-1) < 1.e-14 and p[1]+p[2] >= 2*p[3],
                "outward acceptance")
        controls.append(dict(labels=[u, v], none_phi_psi_both=np.round(p, 10).tolist()))
    return dict(spatial_control=list(interval), controls=controls, all_open=full.round(9).tolist(),
                angular_change=sample.round(9).tolist(), intervals=n,
                minimum_sample=round(float(min(row)), 8), slope_upper=round(float(slope), 7),
                difference_per_width_above=2.30, paired_only=False,
                stationary_incoming_sky=True, physical_prediction=False)
