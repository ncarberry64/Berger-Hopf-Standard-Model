"""Conditional normal response of specular null paths around a neutral spherical cap."""
from functools import lru_cache
from math import comb, cos, pi, sin

import numpy as np
from scipy.special import roots_legendre

from .gap_metric import require
from .organize_flow import array, number


@lru_cache(maxsize=12)
def _quadrature(order):
    g, w = roots_legendre(order)
    return (1+g)/2, w/2


def chord(x, mu, outside=False):
    """Flight time in units of areal radius and angular advance up to orientation."""
    mu = np.asarray(mu)
    require(0 <= x <= pi/2 and np.all((mu > 0) & (mu <= 1)), "smaller cap and incidence")
    if x == 0:
        return (np.full_like(mu, np.inf, dtype=float) if outside else 2*mu), 2*np.arcsin(mu)
    if x == pi/2:
        return np.full_like(mu, pi, dtype=float), np.full_like(mu, pi, dtype=float)
    h, c = sin(x), cos(x)
    flight = 2*np.arctan2(mu*h, -c if outside else c)/h
    theta = 2*np.arctan2(mu, c*np.sqrt(1-mu**2))
    return flight, theta


def weights(ell):
    """Fourier coefficients of P_ell(cos theta) on a great circle."""
    require(isinstance(ell, int) and ell >= 0, "degree")
    k = np.arange(ell+1)
    b = np.array([comb(2*j, j)*comb(2*ell-2*j, ell-j)/4**ell for j in range(ell+1)])
    return 2*k-ell, b


def impedance(x, ell, z, outside=False, order=256):
    """Opposing load per pressure and outward speed for dimensionless Laplace rate z."""
    require(z.real > 0, "positive Laplace half-plane")
    modes, b = weights(ell)
    mu, w = _quadrature(order)
    d, theta = chord(x, mu, outside)
    if x == 0 and outside:
        return 3.+0j
    angle = theta[:, None]*modes
    response = 1/np.tanh(.5*(z*d[:, None]-1j*angle))
    return complex(12*(w*mu**3)@(response@b))


def slow(x, outside=False, order=128):
    """Pressure times this coefficient gives radial stiffness in units of 1/s."""
    mu, w = _quadrature(order)
    d, _ = chord(x, mu, outside)
    return float(24*(w*mu**3)@(1/d))


def retained(x, ell):
    """Weight of rays' stationary Fourier terms, including the antipodal degeneracy."""
    require(0 <= x <= pi/2, "cap angle")
    modes, b = weights(ell)
    return float(b[(modes % 2 == 0) if x == pi/2 else (modes == 0)].sum())


def equilibrium(x, exterior):
    """Equilibrium comparison for a neutral cap without any extra directional force."""
    require(0 <= x <= pi/2 and exterior >= 0, "spherical two-sided pressure")
    curvature = 0. if x == pi/2 else 2*cos(x)
    inside = exterior+curvature
    ci, co = slow(x), slow(x, True)
    common = ci*inside+co*exterior
    share = [retained(x, j) for j in range(5)]
    stiffness = [(j-1)*(j+2)+common*w for j, w in enumerate(share)]
    return dict(angle=number(x), pressure_s_over_sigma=[number(inside), number(exterior)],
                radial_coefficients=array([ci, co]), mode_share=array(share),
                stiffness=array(stiffness), radial_exterior_threshold=number((2-curvature*ci)/(ci+co)),
                quadrupole_compliance=number(1/stiffness[2]))


def anisotropy(exterior):
    """Flat patch, relative displacement per unit quadrupole in the incident exterior sky."""
    require(exterior >= 0, "nonnegative pressure")
    return -2*exterior/(5*(6+exterior))


def audit(electron, identity, restart):
    """Keep the two optical histories separate from the unselected atomic interface."""
    require(restart["turns"] == identity["turns"] == 1431 and
            not identity["physical_boundary_selected"] and not electron["physical_electron_derived"],
            "no identification of the optical electron with an atomic constituent")
    angles = [0., pi/6, pi/3, 1.45, pi/2]
    controls = [equilibrium(x, b) for x in angles for b in (0., 1.)]
    # Positive real part damps distant returns in this transform, not in the physical law.
    z = .5+1j
    samples = []
    for x in angles:
        for outside in (False, True):
            values = [impedance(x, j, z, outside) for j in range(5)]
            check = [impedance(x, j, z, outside, 512) for j in range(5)]
            error = max(abs(np.subtract(check, values)))
            require(error < 1.e-9 and all(u.real > 0 for u in values), "Laplace quadrature")
            samples.append(dict(angle=number(x), outside=outside, error=number(error),
                                real=array(np.real(values)), imag=array(np.imag(values))))
    return dict(status="conditional spherical comparison for a neutral composite",
                assumptions=["separate homogeneous isotropic null populations with specular reflection",
                             "regular positive-tension spherical skin on fixed reference geometry",
                             "neutral exterior monopole, no unresolved stresses in the control",
                             "linear response from the isotropic preparation, no incoming perturbation",
                             "controls vary geometry and pressure without a fit or an assigned atomic size"],
                harmonics=list(range(5)), controls=controls, laplace_rate=[z.real, z.imag],
                impedance=samples, flat_axis_response=[
                    dict(exterior=b, fractional_displacement_per_anisotropy=number(anisotropy(b)))
                    for b in (0., 1., 6., 60.)],
                empirical_reference=None, relative_error=None, physical_prediction=False,
                atomic_radius_derived=False, atomic_binding_derived=False,
                atomic_pressure_selected=False, asymptotic_stability_proved=False)
