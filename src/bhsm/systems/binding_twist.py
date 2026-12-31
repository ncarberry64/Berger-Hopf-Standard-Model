"""Which charge profiles can keep an oriented electric direction during pressure changes?"""
import numpy as np
from numpy.polynomial.chebyshev import chebfit, chebval
from scipy.optimize import brentq
from scipy.special import roots_legendre

from . import renewal_profile as pr, return_contact as rc
from .gap_metric import require


def chart(a, b, order):
    """Legendre rules for one interval or a broadcast array of intervals."""
    z, w = roots_legendre(order)
    a, b = np.asarray(a)[..., None], np.asarray(b)[..., None]
    return (a+b+(b-a)*z)/2, (b-a)*w/2


def normalization(edge):
    t, w = chart(0., np.arccos(edge), 64)
    return (2/np.pi)*(w@((np.cos(t)-edge)**4*np.sin(t)**2))


def primitive(u, phase, edge=.5):
    """Integral of the normalized cap density from phase zero along a fiber."""
    r = np.sqrt(np.asarray(u))
    stop = np.arccos(np.minimum(1., edge/np.maximum(r, 1.e-20)))
    z, w = chart(0., np.minimum(stop, phase), 32)
    return np.sum(w*np.maximum(r[..., None]*np.cos(z)-edge, 0.)**4, axis=-1)/normalization(edge)


def mass(u, edge=.5):
    """Half the unnormalized-in-phase integral around each circle."""
    return primitive(u, np.pi/2, edge)


def opposite(u, phase):
    """Integral back from the far center for the redistributed broad compensation."""
    return mass(u)*(2*phase+4*np.sin(2*phase)/3+np.sin(4*phase)/6)/np.pi


def angular(order):
    """Fiber mismatch, least rearrangement, and squared electric-displacement primitives."""
    cut = brentq(lambda u: mass(u)/np.pi-3*u**2, .25, 1.)
    u, w = chart(cut, 1., order)
    moved = w@(mass(u)/np.pi-3*u**2)
    v, dv = chart(.25, 1., order)
    m = mass(v)
    require(abs(dv@m-np.pi) < 1.e-10, "fiber mass")
    a = np.arccos(.5/np.sqrt(v))
    t, dt = chart(0., a, order)
    left = np.sum(dt*primitive(v[:, None], t)**2, axis=1)+(np.pi/2-a)*m**2
    z, dz = chart(0., np.pi/2, order)
    right = opposite(v[:, None], z)**2@dz
    return np.array([cut, moved, dv@m**2-np.pi**2, dv@left/np.pi, dv@right/np.pi])


def radial(sol):
    """Bounds on P / (sqrt(D) p V_y) after cancelling the common vanishing factor."""
    pat, cap = sol.contact, sol.contact.caps
    s, w = np.cos(cap.x), cap.weight
    _, y, v, z, u, *_ = rc.unpack(pat.pose)
    Y, V, Z, W = np.stack([y[:, 0], v[:, 1], z[:, 0], u[:, 1]])@cap.basis
    h = pat.samples()[0][:, 1]
    D = rc.radial.CAP*pat.r*pat.ratio**2
    J = w@(Y*V+Z*W)
    P = sol.material.P
    ratio = P/(np.sqrt(D)*sol.material.lam*s*V)
    require(np.max(abs(ratio-(Y+Z*W/V)/(np.sqrt(D)*J))) < 1.e-9, "tied angular law")

    data = np.stack([Y, V, Z, W], axis=1)/s[:, None]**pr.K
    x = np.cos(2*cap.x)
    coeff = chebfit(x, data, len(y)-1)
    require(np.max(abs(chebval(x, coeff).T-data)) < 1.e-8, "resolved radial polynomials")
    grid = np.arange(8192)*np.pi/8192
    q = chebval(np.cos(grid), coeff)
    error = (np.arange(len(y))@abs(coeff))[:, None]*np.pi/8192
    require(np.min(q-error) > 0., "oriented open radial interval")
    a, _, b, c = q+error
    upper = np.max((a+b*c/(q-error)[1])*np.cos(grid/2)**pr.K)/(np.sqrt(D)*J)
    C = w@((pat.layer*h)**2)/D
    floor = 1./(D*(w@(1/h**2)))
    return ratio.max(), upper, C, floor


def audit(relaxation, sol):
    old = relaxation["results"]["spin"]["profiles"]["apart"]
    require(old["test_moments"][0] < 0. and old["shift_energy"] > .09 and
            relaxation["results"]["joint"]["charge_and_spin_assigned"], "saved signed pair")
    low, high = angular(56), angular(88)
    require(max(abs(low-high)) < 1.e-9, "angular refinement")
    cut, moved, variance, left, right = high
    sample, upper, C, floor = radial(sol)
    peak = mass(1.)
    critical = [1/(peak*k) for k in (upper, sample)]
    angles = [np.rad2deg(np.arccos(brentq(lambda e: k*mass(1., e)-1., 0., .5)))
              for k in (sample, upper)]
    require(.25 < moved < .26 and .90 < critical[0] <= critical[1] < .91 and
            63 < angles[0] <= angles[1] < 64 and upper*np.pi < .20,
            "restricted alignment and nonzero contact")
    energy = C*((left+right)/2+variance)/2
    mirror = C*(left+variance)/2
    return dict(
        status="conditional electric direction and charge compatibility at launch",
        assumptions=["saved positive Hopf direction, stronger than normalized twist alone",
                     "common folded depth law, unit signed pair, common electric Gauss equation",
                     "no outer radial electric flux, preserved mean field",
                     "no independent energy-sign selection or time evolution inferred"],
        crossing_squared_radius=round(cut, 10), minimum_compensator_mass_moved=round(moved, 9),
        peak_half_integral=round(peak, 9), squared_primitive_near=round(left, 9),
        squared_primitive_far=round(right, 9), half_integral_variance=round(variance, 9),
        ratio_sample_max=round(sample, 10), ratio_envelope=round(upper, 10),
        fixed_orbit_mean_contrast_threshold=np.round(critical, 8).tolist(),
        fixed_orbit_mean_angle_threshold_degrees=np.round(angles, 6).tolist(),
        reallocated_minimum_relative_field=round(1-np.pi*upper, 8),
        electric_increment_floor=round(floor*left/2, 9),
        reallocated_electric_increment=round(energy, 9),
        mirror_electric_increment=round(mirror, 9),
        integrated_electric_stress_increment=np.round([energy, -energy, energy], 9).tolist(),
        contrast_path=[1., .5, 0.], electric_increment_path=np.round([energy, energy/4, 0.], 9).tolist(),
        broadening_excluded_by_direction=False, charge_selected=False, stable_localization=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
