"""Local radial feedback on the conditional regular surface, with a separate optical load."""
from math import cos, sin, pi

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from .gap_metric import require
from .organize_flow import array, number
from .sm_surface_shape import stiffness


def volume_ratio(x):
    """Area times areal radius over volume on a round spatial hypersphere."""
    require(0 <= x < pi/2, "smaller cap or flat limit")
    if x == 0.:
        return 3.
    return (sin(x)/x)**3/quad(lambda u: (sin(x*u)/x)**2, 0., 1.)[0]


def local(x, outside, optical):
    """All three load entries use the same dimensionless pressure unit sigma/s."""
    inward = outside-optical
    electric = 2*cos(x)+inward
    ratio = volume_ratio(x)
    radial = stiffness(x, inward, 0)+4*optical*ratio/3
    return dict(angle=x, outside=number(outside), optical=number(optical),
                electric=number(electric), volume_ratio=number(ratio),
                radial=number(radial), relative_center=number(stiffness(x, inward, 1)),
                quadrupole=number(stiffness(x, inward, 2)))


def radius(electric, optical, tension, outside):
    """Flat comparison. Inputs are energy times radius, tension and net exterior pressure."""
    require(min(electric, optical, outside) >= 0 and tension > 0 and electric+optical > 0,
            "positive energy and tension")
    upper = ((electric+optical)/(8*pi*tension))**(1/3)
    def residual(r):
        return 8*pi*tension*r**3+4*pi*outside*r**4-electric-optical
    return brentq(residual, 0., upper*1.001)


def feedback(adiabatic, optical, rate, slope):
    """Linear scalar response in units of the equilibrium light crossing time."""
    require(adiabatic > 0 and optical > 0 and rate > 0, "regular renewal comparison")
    relaxed = adiabatic-optical*slope
    mat = np.array([[0., 1., 0.], [-adiabatic, 0., optical], [rate*slope, 0., -rate]])
    roots = np.linalg.eigvals(mat)
    require(np.max(abs(np.poly(roots)-[1., rate, adiabatic, rate*relaxed])) < 1.e-9,
            "renewal polynomial")
    stable = 0 < relaxed < adiabatic
    if stable:
        eta = np.array([-slope, 0., 1.])
        h = np.diag([relaxed, 1., 0.])+optical/slope*np.outer(eta, eta)
        decay = mat.T@h+h@mat+2*optical*rate/slope*np.outer(eta, eta)
        require(np.max(abs(decay)) < 1.e-10 and np.linalg.eigvalsh(h)[0] > 0.,
                "positive decay functional")
    return dict(slope=slope, adiabatic=adiabatic, relaxed=number(relaxed), rate=rate,
                stable=stable, largest_real_part=number(max(roots.real)))


def audit():
    # Unit controls screen signs. None selects a physical radius, coupling or clock.
    rows = [local(x, .25, w) for x in (0., .1, .5, 1.) for w in (0., .25, .75)]
    control = rows[2]
    trials = [feedback(control["radial"], control["optical"], 1., slope)
              for slope in (-1., 0., 1., 4., 10.)]
    require([t["stable"] for t in trials] == [False, False, True, True, False],
            "response directions")
    scale = radius(1., 1., 1., 1.)
    return dict(status="conditional joint pressure and response criterion",
                assumptions=["regular thin skin, constant tension and fixed parent curvature",
                             "separate isotropic null component, rest heat flux and pressure work",
                             "fixed-charge equipotential exterior, no magnetic or shear correction",
                             "linear scalar exchange test with no delay, velocity dependence or direct drag"],
                cases=rows, renewal_tests=trials,
                flat_control=dict(inputs=["one per coefficient", "one tension", "one outside pressure"],
                                  radius=number(scale), energy_terms=array([1/scale, 1/scale,
                                                       4*pi*scale**2, 4*pi*scale**3/3])),
                source_law_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
