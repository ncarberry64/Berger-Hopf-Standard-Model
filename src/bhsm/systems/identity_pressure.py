"""Necessary normal tractions for a regular Hopf tube. No parent evolution or fit."""
from math import sqrt

import numpy as np
from numpy.polynomial.legendre import legder, legval

from .gap_metric import require
from .organize_flow import array, number
from .parent_stationary_energy import model
from .sm_surface_flux import profiles
from .sustain_history import ARMS

CUTS = (.4, .5, .6)
COLLARS = (.01, .001, .0001)


def shape_terms(a, m, n, v=0., scale=1.):
    """In conformal time, return inertia and stiffness divided by constant tension.

    The tube encloses y >= a = cos(x)**2. v = dx/deta. The displacement is in x.
    This excludes the variation of the applied pressure, including for (0, 0).
    """
    require(0 < a < 1 and abs(v) < 1 and scale > 0, "regular timelike tube")
    gamma = 1/sqrt(1-v*v)
    weight = scale**3*sqrt(a*(1-a))*gamma
    return weight*gamma**2, weight*((m*m-1)/a + (n*n-1)/(1-a))


def thresholds(a):
    """Dimensionless static load and slopes for positive linear stiffness."""
    c = sqrt(a*(1-a))
    radial, phi, psi = (-shape_terms(a, *mode)[1]/c for mode in ((0, 0), (1, 0), (0, 1)))
    return dict(y=a, inside_minus_outside_L_over_sigma=number((2*a-1)/c),
                restoring_slope_L2_over_sigma=array([radial, phi, psi]),
                distinct_null_pressure_L_over_sigma_for_size=number(3*radial*c/(8*a)),
                fixed_volume_area_quadratic=array([-phi/(16*c*c), -psi/(16*c*c)]))


def read_cut(layer, column):
    """Smooth bulk traces on one chart. No new medium or surface charge."""
    state = np.asarray(column["state"])[:layer.size]
    coeff, density, checks = profiles(layer, state)
    stress = coeff[[1, 3]].T
    charge = np.zeros(coeff.shape[1])
    charge[layer.r.scalar] = density
    rows = []
    for a in CUTS:
        t = 2*a-1
        em, matter = legval(t, stress)
        # First derivative in y is twice the derivative in the Legendre argument.
        change = -.5*legval(t, legder(charge))
        h = 2*np.asarray(COLLARS)
        delta = legval(t+h, stress)-legval(t-h, stress)
        rows.append(dict(y=a, maxwell_rr=number(em), matter_rr=number(matter),
                         sum_rr=number(em+matter), collar_contrast=array(delta.sum(axis=0)),
                         frozen_charge_quadratic=number(change)))
    return dict(cuts=rows, odd_stress_weight=number(abs(stress[1::2]).sum()),
                profile_check=checks["max_error"])


def audit(electron, archives):
    """Compare both stored endpoints and all four disturbances, without stepping."""
    require(set(archives) == {1174, 1430}, "both saved parent cuts")
    spec = archives[1174]["trials"]["e"]["model"]
    require((spec["winding"], spec["degree"], spec["radial_order"]) == (5, 7, 10),
            "saved charged basis")
    layer = model(electron, spec["mu"]).layer
    endpoints = {}
    for turn, archive in sorted(archives.items()):
        require(archive["turns"] == turn and set(archive["comparisons"]) == set(ARMS),
                "saved pressure comparisons")
        endpoint = {}
        for name, column in {"e": archive["trials"]["e"], **archive["comparisons"]}.items():
            require(column["turns"] == turn and column["model"] == spec, "matched pressure model")
            endpoint[name] = read_cut(layer, column)
        endpoints[str(turn)] = endpoint
    return dict(chart="regular optical Hopf tube, y >= a",
                slope_modes=[[0, 0], [1, 0], [0, 1]],
                thresholds=[thresholds(a) for a in CUTS],
                collar_half_width_y=list(COLLARS), endpoints=endpoints,
                smooth_bulk_rr_jump=0, first_harmonic_real_negative_directions=4,
                uniform_pressure_restores_shape=False, environmental_traction_derived=False,
                physical_prediction=False)
