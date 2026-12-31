"""Mechanical cost of a positive-carrier reading of the saved inverse source."""
from fractions import Fraction as Q
from math import isfinite, sqrt

import numpy as np

from .gap_metric import require
from .spike_contact import PI_LO, counterstreams

# A comparison floor for conformal rest energy per absolute unit charge.
# No rest mass or microscopic realization is assigned to the extra source.
MU = Q(".00044")


def cold_load(signed_density, current, stock, mass=MU):
    """Kinetic energy, momentum and spatial stress of the symmetric split."""
    require(isfinite(mass) and mass > 0, "positive conformal mass")
    kinetic = 0.
    momentum, stress = np.zeros(3), np.zeros((3, 3))
    for n, flux in counterstreams(signed_density, current, stock):
        v = flux/n
        speed2 = v@v
        require(speed2 < 1, "timelike carrier")
        gamma = 1/sqrt(1-speed2)
        e = float(mass)*n*gamma
        kinetic += e*speed2/(1+1/gamma)
        momentum += e*v
        stress += e*np.outer(v, v)
    return kinetic, momentum, stress


def lower_cost(flux, stock, mass=MU):
    """Return exact squared Lorentz factor and the factors multiplying gamma."""
    require(0 < flux < stock and mass > 0, "causal mean speed and positive mass")
    speed = flux/stock
    return 1/(1-speed**2), mass*stock, mass*stock*speed**2


def field_allowance(n, error):
    """Upper bound on electric work supplied before the first fast quarter."""
    require(type(n) is int and n >= 12 and 0 <= error <= Q(".00402"),
            "saved early-current estimate")
    stop = Q(1, 4*n)
    photon = 1/(48*PI_LO**2)
    force = Q(7, 3)/(24*PI_LO**2)
    return photon+stop*(4*stop+error)*force


def audit(spikes, redistribution):
    """Reuse the saved angular flux and twist estimates on their own slice."""
    cut = spikes["results"]["contact"]
    twist = spikes["results"]["knot"]
    source = redistribution["results"]["inverse_current"]
    require(source["relative_degree_throughout_inverse_test"] == -1
            and source["field_returns"] and not source["complete_recovery"]
            and source["transverse_amplitude_abs_at_most"] == "1/2"
            and cut["first_harmonic"] == source["first_sufficient_harmonic"] == 12
            and twist["abs_v_at_least"] == "1/8", "inverse family")
    error = Q(twist["endpoint_current_error_below"])
    work = field_allowance(cut["first_harmonic"], error)
    require(work < Q(".00213"), "field work allowance")
    flux = Q(cut["extra_unsigned_charge_mean_above"])
    stock = Q(cut["no_transverse_n12_kinematic_stock_mean_below"])
    # The previous proof uses the absolute latitude flux for this lower bound.
    require(flux == Q("85.30") and stock == Q("89.38"), "saved latitude bound")
    g2, energy, pressure = lower_cost(flux, stock)
    require(flux/stock > Q(".95435")
            and energy**2*g2 > (energy+Q(".09234"))**2
            and pressure**2*g2 > Q(".11992")**2, "Jensen bounds")
    require(Q(".09234")-work > Q(".09021")
            and MU*flux**2/(2*work) > Q("751.5"), "external work or inventory")
    # The normalized principal direction is unchanged by the cold load.
    helicity = Q(twist["twist_per_v_squared_below"])/(4+8*error)**2
    require(helicity < Q("-.43"), "pressure direction")
    return {
        "scope": "additional positive charge carriers in the saved inverse field only",
        "assumptions": [
            "angular conformal frame, normalized volume and no shift",
            "positive timelike carriers with conformal rest mass per unit charge >=0.00044",
            "closed inventory and nondecreasing conformal masses for the work test",
            "cold symmetric two-stream split only for the principal stress direction",
        ],
        "first_fast_quarter_by": "1/48",
        "field_work_on_extra_below": "0.00213",
        "stock_limited": {
            "unsigned_charge_mean_at_most": "89.38",
            "charge_weighted_absolute_normal_speed_above": "0.95435",
            "mean_kinetic_energy_above": "0.09234",
            "mean_latitude_normal_stress_above": "0.11992",
            "initial_kinetic_plus_other_work_above": "0.09021",
        },
        "cold_start_field_only_necessary_unsigned_charge_above": "751.5",
        "cold_start_longitudinal_lorentz_force_sufficient": False,
        "symmetric_split_endpoint_axis_twist_below": "-0.43",
        "positive_shear_free_contact_from_split_alone_on_twisted_patch": False,
        "applies_to_reference_deficits": False,
        "physical_mass_selected": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
