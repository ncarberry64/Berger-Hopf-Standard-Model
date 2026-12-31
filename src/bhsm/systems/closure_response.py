"""A common kinetic response, with both gauge directions and no extra charge carrier.

This conditional evolution takes a coefficient history as input. It does not
supply a material equation for that history. See docs/closure_response.md.
"""
from fractions import Fraction as Q

from .gap_metric import require
from .redistribution_neutral import K, WMIN, WMAX, MU

I_MAX, PRODUCT_MAX = Q(1, 8000), Q(5, 4)
EPS, GROWTH = Q(1, 128), Q("1.016")
LEG, ETA, POT = Q(".000020"), Q("1e-7"), Q(".0000074")
LAMBDA = Q(".00317")


def example(t, peak=10000, ramp=1e-5):
    """C1 rise, hold and fall. Return z and d(log z)/dt for t in the unit interval."""
    require(0 <= t <= 1 and peak >= 1 and 0 < ramp < .5, "admissible coefficient pulse")
    x = min(t, 1-t)/ramp
    if x >= 1:
        return peak, 0.
    z = 1+(peak-1)*x*x*(3-2*x)
    return z, (1 if t < .5 else -1)*6*(peak-1)*x*(1-x)/(ramp*z)


def constants():
    """Retain the scales and the band bounds of the pinned spatial proof."""
    lo, hi = Q("3.14"), Q(22, 7)
    require(Q(".00316") < 1/(32*hi**2) and 1/(32*lo**2) < LAMBDA
            and Q(".01349") < 2/(15*hi**2) and 2/(15*lo**2) < K
            and 2*WMIN/(60*hi**2) > 53**2
            and K*WMAX*(1+EPS)**2/4 < 56**2, "positive couplings and moving masses")
    c1, v = Q("2.26"), Q(".867")
    require(c1*c1 > 5*Q("1.01")**2 and v*v > Q(3, 4)
            and Q("2.5")**2 > Q(28, 5)*Q("1.01")**2
            and Q("2.5")+3*LEG < Q("2.51") and Q("1.415")**2 > 2,
            "spatial lift and multiplication")
    source = (20+12*LEG)*LEG
    require(12*(c1+LEG)**2 < 67 and 4*v+source < Q("3.47")
            and v/2+Q(3, 8)*source < Q(".435")
            and 4*v*c1+source < 8 and v*c1/2+Q(3, 8)*source < Q("1.01"),
            "massive free currents plus changes")
    require(4*LAMBDA*v/3 < Q(".00367") and K*v/6 < Q(".00196")
            and c1*Q(".00367") < Q(".0084") and c1*Q(".00196") < Q(".0045")
            and 1/(1-2*EPS) < GROWTH, "initial gradients and radius variation")


def bounds(area=I_MAX, product=PRODUCT_MAX):
    """Bound integrated potentials and feedback for a monotone rise and fall.

    area bounds integral 1/z, product bounds max(z) times that integral.
    Their separate upper bounds need not be jointly attained.
    """
    require(0 < area <= I_MAX and 1 <= product <= PRODUCT_MAX, "outside sufficient range")
    constants()
    root = Q(".0112")
    require(root**2 > area and root*root > 0, "upper square root")
    b = ETA
    scalar = GROWTH**2*(3*POT**2*(1+3*b)/4+67*MU/WMIN+Q(9, 2)*b*b*(1+b))
    phase = (6*b*POT+K*MU*(1+EPS)*67/(2*53**2))/(1-3*b)
    spatial = 3*56**2*(2*b+3*b*b)*POT
    require(scalar < b and phase < Q("7.4e-8"), "radial and phase bootstraps")
    # Integrate the norm of the wave, then use N' and Phi' to estimate
    # the potentials without losing a power of sqrt(z).
    pair = GROWTH*product*((K*Q("1.01")+spatial)*area/2+56*phase*root)
    pot = 4/WMIN+Q("1.415")*GROWTH**2*(Q(".0045")*area+pair+phase)
    photon = Q(".0084")*area+LAMBDA*8*product*area/2
    matter = MU*(EPS/2+(1+EPS)*b)+Q(3, 8)*pot
    leg = Q("2.51")*(matter+photon)
    gap = Q(".00044")*(Q(".266")-(2+2*MU)/30)/(4*Q("1.001"))
    require(pot < POT and photon < Q(".0000031") and matter < Q(".0000046")
            and leg < LEG and gap-leg > Q("2.5e-6"), "all-time gap")
    # Bound the weighted kinetic energies of BOTH gauge directions.
    light = Q(".00367")+LAMBDA*Q("3.47")*product
    dark = Q(".00196")+GROWTH*product*(K*Q(".435")+spatial)
    dark_l2 = dark*root+GROWTH*product*56*phase
    pressure = light**2*area/(2*Q(".00316"))+dark_l2**2/(2*Q(".01349"))
    require(pressure < Q(".000007"), "conformal gauge pressure")
    return dict(leg=leg, gap=gap-leg, photon=photon, matter=matter,
                neutral=pot, pressure=pressure, peak_displacement=light)


def radial_work(deficit):
    """Only the explicit radial derivative of z is an extra work channel here."""
    # Tangential Dirac pressure in conformal units at fixed z. Both occupied
    # and both removed legs contribute with the same sign to the free trace.
    free = 8-2*MU/30-2*MU**2
    leg_cost = (Q("2.5")+Q("1.5"))*LEG+Q("1.5")*LEG**2
    coupling = Q(".0000031")+Q(3, 8)*POT
    scalar = WMAX*(1+EPS)**2*(ETA**2+(1+ETA)**2*POT**2+3*ETA**2*(1+ETA)**2)
    require(free-4*(leg_cost+coupling)-scalar > Q("7.9"), "positive canonical angular trace")
    require(deficit*Q("7.9") > 3000*Q(".000007"), "radial sensitivity requirement")


def audit(redistribution, cycle, recovery, restoration, induction, parent, finite):
    n = redistribution["results"]["neutral"]
    require(n["scalar_inertia_at_launch_between"] == [str(WMIN), str(WMAX)]
            and n["abs_s_at_most"] == "mu0/30"
            and redistribution["results"]["inverse_current"]["extra_current_supplied_by_parent"] is False
            and cycle["results"]["rank"]["upper_block_rank_loss_within_budget"]
            and recovery["results"]["finite_time"]["margin"]["relative_degree"] == -1
            and restoration["results"]["weights"]["weight_parameter"] == "s = 2 p_low - 1"
            and Q(".00044") < Q(induction["mu0"]) == Q(finite["results"]["screened"]["mu0"]) < MU
            and Q(finite["results"]["screened"]["q_squared_over_Z"]) == Q(1, 16)
            and parent["results"]["antipodal"]["net_electric_charge"] == 0, "same initial data")
    bounds()
    # The profile is an existence witness for the inequalities on histories.
    I = Q(1, 10000)+2*Q(1, 100000)
    require(I < I_MAX and 10000*I < PRODUCT_MAX, "nonempty sufficient class")
    require(1-Q(1, 2)+Q(1, 24)+MU**2/4+4*(LEG+LEG**2) < Q(".542"),
            "final signed dipole")
    radial_work(Q(cycle["results"]["fixed_material"]["round_pressure"][
        "extra_time_integrated_radial_pressure_over_integrated_trace_above"]))
    return {
        "scope": "sufficient conditional evolution with a homogeneous common positive kinetic weight",
        "assumptions": ["same launch and local weights 6z and 10z, no independent electric source",
                        "positive quartic and full aligned neutral and scalar equations",
                        "unit conformal period with prescribed round amplitude from 0 to 1/128",
                        "C1 weight rises from one, then falls to one, zero endpoint slopes"],
        "abs_s_at_most": "mu0/30", "reciprocal_integral_at_most": str(I_MAX),
        "peak_times_reciprocal_integral_at_most": str(PRODUCT_MAX),
        "example_only": {"peak": 10000, "duration_of_each_ramp": "1/100000"},
        "peak_at_least_in_this_sufficient_class": 8000, "minimum_physical_peak_selected": False,
        "time_closed": ["0", "1"], "relative_degree_throughout": -1,
        "leg_error_below": "0.000020", "minimum_rest_block_singular_values_above": "0.0000025",
        "photon_potential_below": "0.0000031", "neutral_potentials_below": "0.0000074",
        "integrated_non_photon_free_leg_rms_forcing_below": "0.0000046",
        "polarization_charge_and_current_return": True, "signed_charge_total": 0,
        "signed_legs_dipole_at_one_below": "0.542", "field_return": False,
        "integrated_conformal_gauge_energy_below": "0.000007",
        "if_only_added_radial_stress_is_explicit_weight_work": {
            "requires_unchanged_angular_projection_and_previous_two_radial_terms": True,
            "absolute_logarithmic_radial_sensitivity_must_exceed_somewhere": 3000},
        "coefficient_equation_derived": False, "pressure_closed": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
