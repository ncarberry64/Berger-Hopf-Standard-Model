"""Gauge variation of a moving cap projection and first harmonic constraints."""
from fractions import Fraction as Q
from math import isfinite

from flint import arb, ctx

from .gap_metric import require


def radial_flux(dipole, rate, probability_tail, angular_tail, probability_tail_rate):
    """Outward dipole flux across a fixed cut, including normalization motion."""
    return probability_tail_rate*dipole+(probability_tail-angular_tail)*rate


def field_reading(angular_E, radial_E, radial_curl, beta, tail_difference, beta_tail_rate):
    """Integrand for <grad(t), E_obs>, with the input fields already paired.

    angular_E and radial_curl are paired with grad(t), radial_E with t.
    The mixed spatial curvature is F_xi, with x increasing toward the tip.
    """
    return beta*angular_E+3*tail_difference*radial_E-beta_tail_rate*radial_curl


def energy_floor(d, reading, m, r):
    """Least quadratic cost with two independent linear constraints.

    m is the direct kinetic norm squared of G=(grad t,0,0), r the dual
    norm squared of the field readout. Omits all other Maxwell constraints.
    """
    require(m > 0 and r > 0 and m*r > 9/16 and all(isfinite(x) for x in (d, reading, m, r)),
            "independent finite Gauss and moving field constraints")
    return .5*(d*d/m+(reading+.75*d/m)**2/(r-9/(16*m)))


def round_overlap(*, weighted=False):
    """Upper enclosure of m*r/(3/4)^2 on the identity cap at rest.

    The optional smooth Gauss test makes use of the known volume source.

    Riemann intervals start at the pole. The first radial term has a
    removable singularity controlled by the integral tail estimate.
    """
    with ctx.workprec(96):
        pi = arb.pi()
        zeta = 512*(43264-3675*pi**2)/(11025*pi**5)
        require(1 < zeta < 2, "finite identity ruler")
        k = 15/(2*pi*zeta)
        cells = 16384 if weighted else 4096
        h = pi/(2*cells)
        mass = tangential = radial = tail = norm = arb(0)
        left = arb(0)
        for i in range(cells):
            end = (i+1)*h
            u = (2*end-(2*end).sin())/pi
            right = u*(2-u)
            carrier = left.union(right)
            s = (arb(2*i+1, 1)*h/2).sin()
            if weighted:
                c = (arb(2*i+1, 1)*h/2).cos()
                c2 = c*c
                w = s*(1+c2/6)
                dw = c*(1+(3*c2-2)/6)
                norm += h*k*zeta*carrier*carrier*s*s*w
                mass += h*carrier*s*(w*w+s*s*dw*dw/3)
            else:
                mass += h*carrier*s
            cubed = k*k*carrier*carrier*carrier
            tangential += h*cubed*s
            increment = h*k*carrier*carrier*s*(zeta*s-1)
            if i:
                partial = tail+arb(".5", ".5")*increment
                radial += 3*h*partial*partial/(left*(i*h).sin()**3)
            else:
                radial += 3*cubed*h*h*pi/2
            tail += increment
            left = right
        if weighted:
            require(norm > 0, "positive test normalization")
            mass /= norm*norm
        require(tail.contains(0) and mass*tangential > 1, "distinct unit readings")
        return (mass*(tangential+radial)).upper()


def bounds(mu, first):
    """Rational launch, speed and reversal bounds, independent of kinetic scale."""
    require(0 < mu < Q(".00045") and first >= 12, "saved mass and inverse harmonic range")
    x = 1-mu**2/Q("4.5")
    d = Q(".999999")
    omega = 1-mu**2/3
    require((1+x*x)*(1-(mu/30)**2)/2 > d*d, "free dipole")
    speed2 = x*x+(d*omega/8)**2
    require(speed2 > Q("1.0156") and speed2*Q(".99228")**2 > 1
            and x*x+(d*omega/3000)**2 > 1, "causal current obstruction")
    retained = 1-4/(3*first*d)
    require(retained > Q(".88888"), "signed dipole stays positive")
    require(round_overlap() < arb("1.0954")
            and (1+retained/19)**2 > Q("1.0954"), "integrated cap field cost")
    require(round_overlap(weighted=True) < arb("1.06")
            and (1+retained/30)**2 > Q("1.06"), "distributed cap field cost")
    return {
        "initial_dipole_above": str(float(d)),
        "speed_squared_at_power_eight_above": "1.0156",
        "necessary_relative_angular_weight_at_power_eight_below": ".99228",
        "necessary_power_with_unmodified_angular_weight_above": 3000,
        "first_reversal_time": "1/(3n)",
        "remaining_dipole_fraction_above": ".88888",
        "identity_stationary_overlap_squared_below": "1.0954",
        "identity_stationary_field_cost_over_intrinsic_launch_above": 19,
        "distributed_stationary_weighted_overlap_squared_below": "1.06",
        "distributed_stationary_field_cost_over_intrinsic_launch_above": 30,
    }


def audit(redistribution, cycle, recovery, restoration, induction, parent, finite):
    inverse = redistribution["results"]["inverse_current"]
    mu = induction["mu0"]
    scalar = recovery["results"]["scalar"]
    require(inverse["abs_s_at_most"] == cycle["results"]["rank"]["abs_s_at_most"] == "mu0/30"
            and mu == finite["results"]["screened"]["mu0"]
            and scalar["equal_weights"]["d"] == induction["coefficients"]["charge_moment_at_launch"]
            and parent["results"]["antipodal"]["combined_antipode_and_charge_reversal"]
            and restoration["results"]["moving_nodes"]["lower_edge_A"]["s_at_launch"]
            == scalar["edges"]["lower_edge_A"]["s_at_launch"], "same four-leg projection")
    require(inverse["field_returns"] and not inverse["extra_current_supplied_by_parent"]
            and inverse["peak_extra_current_projection_abs_above"] == "71",
            "inverse current is a requirement only")
    return {
        "scope": "electric variation and dipole test for the existing neutral truncation",
        "assumptions": [
            "same four legs and lower scalar component, no charged weak vectors or other carriers",
            "normalized radial-gauge connection reading on reflected round angular orbits",
            "regular tips, no independent face flux or gauge field mixing in the electric direction",
            "positive instantaneous electric response, no magnetoelectric terms",
        ],
        "tests": bounds(Q(mu), inverse["first_sufficient_harmonic"]),
        "additional_free_material_current_in_tested_sector": False,
        "depth_flux_changes_integrated_dipole_by_itself": False,
        "local_dirac_lift_per_leg_with_tested_weights": False,
        "signed_current_alone_subject_to_single_leg_speed_bound": False,
        "common_parent_electric_reversal_compatible": False,
        "all_moving_cap_readings_excluded": False,
        "parent_solved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
