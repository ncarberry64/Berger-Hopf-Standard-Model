"""Spatial neutral and radial feedback. See docs/redistribution_neutral.md."""
from fractions import Fraction as Q

from .gap_metric import require


T, EPS = Q(4, 5), Q(".033")
RMIN, R, TV = 1-EPS, 1+EPS, Q(".08")
K, MU = Q(".01353"), Q(".00045")
WMIN, WMAX = Q(869000), Q(870000)
LOW, HIGH = Q(52), Q(57)
GROW = Q("1.088")
POT, SCALAR, VECTOR = Q(".000128"), Q("1e-7"), Q(".0002")
CHARGE = Q(3, 8)


def driven():
    """Free massive legs driving the two polarizations on the moving sphere."""
    require(2/(15*Q("3.14")**2) < K
            and LOW**2 < 2*WMIN*RMIN**2/(60*Q(22, 7)**2)
            and K*WMAX*R**2/4 < HIGH**2, "difference-field frequency bounds")
    require(1/(1-TV) < GROW and GROW**2 < Q("1.19"), "integrated radius variation")
    # Shift each oscillator by its slowly varying force divided by frequency squared.
    free_phi = Q("6e-6")
    long = GROW*(K/6+K/6*(1+2*TV)/LOW+2*TV*free_phi)
    trans = GROW*K/2*(1+2*TV)/LOW
    phi = (K/2+3*long)/LOW**2
    require(phi < free_phi, "close longitudinal Gauss bootstrap")
    g = long/LOW+K/6/LOW**2
    h = trans/LOW+K/2/LOW**2
    weight, gn, hn = map(Q, ("2.348", ".867", ".817"))
    require(weight**2 > Q("1.05")**2*5 and gn**2 > Q(3, 4) and hn**2 > Q(2, 3),
            "round degree-one norms")
    mean = 4/(WMIN*RMIN**2)
    harmonic = weight*(phi/2+g*gn+h*hn)
    require(harmonic < Q(".000117") and g < Q(".000050") and h < Q(".000006"),
            "free neutral potentials")
    return mean, harmonic


def feedback(mean, harmonic):
    """Close simultaneous bootstrap on the radial scalar and neutral vector."""
    # The two terms are the spinor remainder and first photon correction
    # from cycle_rank. The free leg has grade one and RMS one.
    slope, quad = Q(".000225"), Q(".0082")
    end = slope*T+quad*T*T
    integrated = slope*T*T/2+quad*T**3/3
    source = Q("20.1")
    require(end < Q(".0055") and 20+12*end < source
            and Q("2.348")+end < Q("2.36") and 12*Q("2.36")**2 < 67,
            "saved leg and signed-source bounds")
    b = SCALAR
    radial = (3*POT**2*(1+3*b)/4 + 67*MU/(WMIN*RMIN)
              + Q(9, 2)*b*b*(1+b))
    require(3*b < 1 and GROW**2*T*radial < b and T < 1,
            "scalar energy and positive modulus")
    current = K*CHARGE*source*integrated
    spatial = 3*HIGH**2*(2*b+3*b*b)*POT
    angular = (6*b*POT + K*MU*R*67/(2*LOW**2))/(1-3*b)
    energy = GROW*(current+T*(spatial+HIGH*angular))
    residual = Q("1.415")*VECTOR/LOW
    require(energy < VECTOR and Q("1.415")**2 > 2 and mean+harmonic+residual < POT,
            "vector energy and potential bootstrap")
    # Only the driven first harmonic uses the antipodal parity improvement.
    require(Q("1.76")**2 > 14*Q("1.05")**2/5, "first-harmonic multiplier")
    bound = MU*(EPS+R*b)+CHARGE*POT
    forcing = (MU*(Q("2.348")*EPS+Q("2.5")*R*b)
               + CHARGE*(Q("2.348")*mean+Q("1.76")*harmonic+Q("2.5")*residual)
               + 3*bound*end)
    require(bound < Q(".000063") and forcing < Q(".000123"), "grouped forcing")
    return forcing


def audit(cycle, recovery, restoration, induction, parent, finite):
    rank = cycle["results"]["rank"]
    scalar = recovery["results"]["scalar"]
    antipode = parent["results"]["antipodal"]
    screen = finite["results"]["screened"]
    require(rank["upper_block_rank_loss_within_budget"]
            and rank["interval_open"] == ["3/50", "4/5"]
            and rank["abs_s_at_most"] == "mu0/30"
            and Q(rank["Dirac_budget"]) == Q(1, 20000)
            and Q(rank["metric_budget"]) > 0, "saved rank proof")
    require(WMIN < Q(scalar["W_over_R0"]) < WMAX
            and scalar["longitudinal_energy_ratio"] == "16/15"
            and Q(scalar["equal_weights"]["momentum"]) > 0
            and restoration["results"]["weights"]["weight_parameter"] == "s = 2 p_low - 1"
            and induction["radius_ratio"] == "1 + epsilon sin^2(pi tau)"
            and Q(".00044") < Q(induction["mu0"]) == Q(screen["mu0"]) < MU
            and Q(screen["q_squared_over_Z"]) == Q(1, 16)
            and antipode["phase_on_both_deficits"] == "pi"
            and antipode["net_electric_charge"] == 0, "same launch, neutral inertia and photon")
    forcing = feedback(*driven())
    require(forcing < Q("2.5")*Q(rank["Dirac_budget"]), "apply existing rank obstruction")
    return {
        "scope": "conditional theorem on a prescribed moving round sphere",
        "assumptions": ["opposite-side launch, both spins, no free radiation or other sources",
                        "local neutral kinetic weights 6 and 10, uniform initial scalar momentum",
                        "positive scalar quartic, initial unit modulus at rest, aligned rest frame"],
        "radius_ratio_at_launch": "1", "radius_ratio_between_inclusive": ["0.967", "1.033"],
        "log_radius_total_variation_at_most": "0.08", "abs_s_at_most": "mu0/30",
        "scalar_inertia_at_launch_between": [str(WMIN), str(WMAX)],
        "difference_vector_reference_mass_between": [str(LOW), str(HIGH)],
        "through": str(T), "scalar_modulus_error_below": str(SCALAR),
        "neutral_vector_energy_norm_error_below": str(VECTOR),
        "neutral_potentials_norm_sum_below": str(POT),
        "mass_and_neutral_multiplier_below": "0.000063",
        "mass_and_neutral_leg_forcing_below": "0.000123",
        "rank_proof_forcing_allowance": "0.000125", "rank_loss_interval_open": rank["interval_open"],
        "upper_block_rank_loss_with_neutral_feedback": True,
        "responding_parent_geometry_solved": False, "winding_after_zero_determined": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
