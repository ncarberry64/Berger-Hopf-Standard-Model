"""Which symmetries must a material ripple break to prepare both angular sectors?"""
import numpy as np
from scipy.special import eval_jacobi

from .gap_metric import require


def hit(y, covector, rate, slope, tilt):
    """Rest-frame specular impulse on phi=Phi(t,y,psi) in the reference optical chart."""
    require(0 < y < 1, "regular chart")
    inv = np.array([-1., 4*y*(1-y), 1/y, 1/(1-y)])
    n = np.array([-rate, -slope, 1., -tilt])
    den = n@(inv*n)
    require(den > 0, "timelike contact")
    p = np.asarray(covector)
    return p-(2*((p*inv)@n)/den)[..., None]*n


def spectrum(m, degree=4):
    """Quadratic layer energy along a second-azimuth harmonic, integrated in sqrt(y)."""
    require(m >= 0 and int(m) == m, "absolute Fourier number")
    r, w = np.polynomial.legendre.leggauss(2*degree+int(m)+6)
    y = ((1+r)/2)**2
    j = np.arange(degree+1)
    pol = eval_jacobi(j, m, .5, 2*y[:, None]-1)
    der = (j+m+1.5)*eval_jacobi(np.maximum(0, j-1), m+1, 1.5, 2*y[:, None]-1)
    der[:, 0] = 0.
    z = (1-y)[:, None]
    f = z**(m/2)*pol
    df = z**(m/2)*(der-.5*m*pol/z)
    measure = 1.5*w*y
    gram = (f.T*measure)@f
    elastic = (df.T*(measure*4*y*(1-y)))@df+(f.T*(measure*m*m/(1-y)))@f
    expected = (2*j+m)*(2*j+m+3)
    require(np.max(abs(elastic-gram*expected)) < 1.e-9, "layer frequencies")
    return expected.astype(int).tolist()


def audit(orbits, returning):
    rigid = orbits["rigid_energy"]
    inherited = returning["results"]["mean"]["initial"]["energy"]
    return dict(status="conditional symmetry test at fixed signed totals",
                assumptions=["fixed reference optical bulk or shared moving symmetry",
                             "reciprocal scale-independent scattering", "same endpoint chart"],
                absolute_second_transfer_needed=orbits["inherited_absolute_deficit"],
                complete_sky_energy_change=round(float(inherited-rigid), 8),
                squared_frequencies={str(m): spectrum(m) for m in (0, 1, 2, 4)},
                constant_pattern_net_work=0., physical_prediction=False,
                nonaxisymmetric_capture_derived=False)
