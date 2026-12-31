"""Regular-side collision tests under BHSM's fine-structure area action.

Use a translationally invariant patch per transverse width. There is no
worldvolume, metric, or membrane law assigned to the pure seed.
"""
import numpy as np

from .gap_metric import require


def bump(s):
    """Central tangent reaches pi/2 only at its center."""
    return .5*np.pi*np.maximum(1-np.asarray(s)**2, 0.)**3


def profile(s):
    # Remote shoulders cancel transverse displacement and transverse impulse.
    return bump(s)-np.arcsin(.5*np.sin(bump(s-3)))-np.arcsin(.5*np.sin(bump(s+3)))


def tangents(s, t, opposing=True):
    """Unit tangents along the two characteristics in the normal section."""
    a, b = profile(s-t), profile(s+t)*(-1 if opposing else 1)
    return np.stack([np.cos(a), np.sin(a)]), np.stack([np.cos(b), np.sin(b)])


def area(s, t, opposing=True):
    """Square root of minus the worldvolume determinant, per transverse coordinate."""
    left, right = tangents(s, t, opposing)
    return np.sum((left+right)**2, axis=0)/4


def budget(nodes=48):
    """Both packets together. Energy in units of tension times width times pulse length."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    angles = np.stack([profile(x+d) for d in (-3, 0, 3)])
    impulse = np.sum(np.sin(angles)@w)
    missing = np.sum((1-np.cos(angles))@w)
    require(abs(impulse) < 1.e-12 and missing > 0, "balanced shoulders")
    return float(missing)


def window(t):
    """Projected length at first contact, equal to arclength for opposing deflections."""
    # t is a half-length in units of characteristic coordinate, 0 < t <= 1.
    x, w = np.polynomial.legendre.leggauss(48)
    return float(t*w@np.cos(profile(x*t)))


def incoming(h):
    """Energy and momentum of the focused strip in units of gamma times width times L."""
    require(0 < h <= 1, "central strip")
    x, w = np.polynomial.legendre.leggauss(64)
    theta = profile(h*x)
    length = h*(w@np.cos(theta))
    p = h*(w@np.sin(theta))
    # Compute E - |P| directly to avoid cancellation near the first degenerate point.
    minus = 2*h*(w@np.sin((np.pi/2-theta)/2)**2)
    mass = np.sqrt(minus*(2*h+p))
    return np.array([2*h, p, length, mass, mass-length])


def audit(registered):
    require(registered["validation_passed"] and
            registered["interface_stiffness"]["classification"] == "GAMMA1" and
            registered["formation_number"]["classification"] == "RHO-B2" and
            not registered["FSC"]["exact_decimal_selected"], "symbolic interface law")
    e = budget()
    require(abs(e-budget(88)) < 1.e-12, "collision energy quadrature")
    grid = np.linspace(-5., 5., 501)
    t = np.linspace(-1., 0., 129)
    same = area(grid[:, None], t, False)
    opposite = area(grid[:, None], t)
    require(np.min(same) >= .25-1.e-12 and np.sum(opposite < 1.e-19) == 1 and
            area(0., 0.) < 1.e-25, "orientation and loss of regularity")
    # The physical width scales cubically, while energy per characteristic label is constant.
    widths = [window(h) for h in (.1, .05, .025, .0125)]
    require(abs(widths[-2]/widths[-1]-8.) < .01, "local concentration")
    local = incoming(.1)
    require(0 < local[4] < local[2] < local[0] < e and
            abs(local[3]**2+local[1]**2-local[0]**2) < 1.e-13, "strip four-momentum")
    return dict(scope="regular planar strip of a two-dimensional spatial interface",
                rule="gamma = alpha_FSC / ell^3", energy_per_gamma_width_length=round(e, 12),
                total_linear_momentum=[0, 0], matched_minimum_area_lower=.25,
                opposing_first_degenerate_time=0.,
                characteristic_half_widths=[.1, .05, .025, .0125],
                central_patch_at_tenth=dict(energy=.2, momentum_magnitude=round(float(local[1]), 12),
                    invariant_energy=round(float(local[3]), 12),
                    invariant_excess_above_static_area=round(float(local[4]), 12),
                    energy_per_arclength_ratio=round(float(local[0]/local[2]), 8)),
                projected_widths=[round(v, 14) for v in widths],
                time_to_contact=(-t[::-1]).round(9).tolist(),
                central_area_opposing=area(0., t[::-1]).round(12).tolist(),
                central_area_matched=area(0., t[::-1], False).round(12).tolist(),
                physical_seed_break_derived=False, outgoing_partition_selected=False,
                point_energy_at_first_loss=0.)
