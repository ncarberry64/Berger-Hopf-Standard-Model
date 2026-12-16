"""First-order orbital probe of the field in a corrugated three-sheet slab.

The circular path is a diagnostic constraint, never selected by the curvature.
Lengths, energies, potentials and fluxes here use one common natural unit.
"""
from dataclasses import dataclass
from math import expm1, hypot, isfinite, pi, sinh, sqrt

from scipy.special import j0, j1

from .gap_metric import fmt, require
from .gap_stack import Pattern, ZERO, kernel
from .graphene_registry import AB, SP, period_nm, star


@dataclass(frozen=True)
class Loop:
    radius: float
    mass: float
    charge: float
    winding: int

    def __post_init__(self):
        require(self.radius > 0 and self.mass >= 0 and self.charge != 0 and
                type(self.winding) is int and self.winding != 0, "nonzero traveling mode")


def disk_factor(t):
    return 2*j1(t)/t if t else 1.


def mode(k, H, g, voltage, coupling, radius, lower, upper):
    """Midplane potential, shift circulation and its Maxwell flux for one shell.

    Each row stores the value and its opening derivative at fixed geometry
    amplitudes, voltage, coupling, physical wavenumber, screening and radius.
    coupling = kappa Z s/(2 q_source), signed.
    """
    (a, w), _, _ = kernel(k, H, g)
    h = k*H/2
    link = k/sinh(h)/(2*a+g)
    field = voltage/H
    disk = pi*radius**2*disk_factor(k*radius)
    U = field*link*(lower-upper)
    U_H = U*(-1/H-a/2+w)
    circulation = coupling*k*k*disk
    J = (H+expm1(-k*H)/k)/(4*sinh(h))
    J_H = -expm1(-k*H)/(4*sinh(h))-a*J/2
    flux_scale = -circulation*field**2*(lower+upper)/2
    return ((j0(k*radius)*U, j0(k*radius)*U_H),
            (circulation*U, circulation*U_H),
            (flux_scale*J, flux_scale*(J_H-2*J/H)))


def sample(pattern, k0, offset, center, H, g, voltage, coupling, radius):
    """Sum the two Fourier families at the same center in registry coordinates."""
    shifted = tuple(x-y for x, y in zip(center, offset))
    fields = []
    for c, j in [(pattern.first, 1), (pattern.second, pattern.order)]:
        fields.append(mode(k0*sqrt(j), H, g, voltage, coupling, radius,
                           c*star(center, j), c*star(shifted, j)))
    return tuple(tuple(u+v for u, v in zip(first, second))
                 for first, second in zip(*fields))


def orbital(loop, fields, applied_flux=0.):
    """Isolate the corrections to a circulating charged test mode at fixed flux."""
    (phi, dphi), (shift, dshift), (flux, dflux) = fields
    r, m, q = loop.radius, loop.mass, loop.charge
    L = 2*pi*r
    p = (2*pi*loop.winding-q*applied_flux)/L
    energy = hypot(m, p)
    require(p != 0 and isfinite(energy), "traveling branch only")
    base = q*p/(L*energy)
    dragging = q*shift/L**2
    magnetic = -q*q*m*m*flux/(L**2*energy**3)
    return {
        "level": energy+q*phi+p*shift/L-base*flux,
        "reference_current": base,
        "current_from_shift": dragging, "current_from_flux": magnetic,
        "total_current": base+dragging+magnetic,
        "moment_change": pi*r*r*(dragging+magnetic),
        "electric_opening_force": -q*dphi,
        "geometric_opening_force": -p*dshift/L+base*dflux,
        "total_opening_force": -q*dphi-p*dshift/L+base*dflux,
    }


def audit(registry):
    # One fixed length unit of 1 nm. The numerical source is synthetic.
    loop = Loop(2., 1., -1., 5)
    k0 = 4*pi/(sqrt(3)*period_nm(1.))
    results = {}
    for order in (3, 4):
        pattern = Pattern.saved(registry["offset_test"]["two_shell_models"][str(order)], order)
        rows = {}
        for key, shift in [("aligned", ZERO), ("bond", AB), ("saddle", SP)]:
            fields = sample(pattern, k0, shift, ZERO, pattern.H, 0., .1, -.01, loop.radius)
            result = orbital(loop, fields)
            rows[key] = {
                "mean_potential": fmt(fields[0][0]), "shift_circulation": fmt(fields[1][0]),
                "metric_magnetic_flux": fmt(fields[2][0]),
                "orbital": {k: fmt(v) for k, v in result.items()},
            }
        results[str(order)] = rows
    return {
        "status": "conditional orbital principal symbol to first order in the heights",
        "source": "same two illustrative profiles, angle 1 degree, center at lower AA",
        "assumptions": [
            "c = hbar = 1, length unit 1 nm, no SI conversion of this artificial drive",
            "externally constrained midplane orbit, no spin transport or probe feedback",
            "uniformly sampled centers give zero first-order correction, local values only",
            "no carbon band, electrostatic loading or occupied population inferred",
        ],
        "inputs": {"radius": "2", "mass": "1", "charge": "-1", "winding": 5,
                   "g": "0", "voltage": "0.1", "signed_coupling": "-0.01", "applied_flux": "0"},
        "profiles": results, "empirical_reference": None, "relative_error": None,
        "stable_loop_selected": False, "macroscopic_moment_inferred": False,
    }
