"""Large round contractions with all neutral feedback. See redistribution_contraction.md."""
from fractions import Fraction as Q
from math import factorial

from . import redistribution_neutral as neutral
from .cycle_rank import _integral, _at
from .gap_metric import require


K, MU, R, HIGH, T = neutral.K, neutral.MU, neutral.R, neutral.HIGH, neutral.T
MIN, TV, LOW = Q(".57"), Q("1.2"), Q(30)
H, G = Q("2.42"), Q("3.33")
P, ETA = Q(".0005"), Q(".000003")
D, B, L = Q(".000455"), Q(".00045"), Q(".0082")
FIRST, SIDE = Q(".06"), Q(".003")
DRIFT = MU*(1-MIN)
EXTRA = Q(".0004")


def exp_upper(x):
    """Positive Taylor series and geometric tail for 0 < x <= 1.2."""
    return sum(x**j/factorial(j) for j in range(12))+x**12/factorial(12)/(1-x/13)


def potentials():
    """Normalized oscillator energy controls contraction independently of speed."""
    require(exp_upper(TV) < G and G < MIN*H**2, "log variation factors")
    require(LOW**2 < 54**2*MIN**2 and HIGH**2 > K*neutral.WMAX*R**2/4
            and 54**2 < 2*neutral.WMIN/(60*Q(22, 7)**2), "moving and initial masses")
    trial = Q(".000021")
    l = H*(K/(6*54)+K*(1+2*TV)/(6*LOW**2)+2*TV*trial/LOW)
    n = H*K*(1+2*TV)/(2*LOW**2)
    phi = K/(2*LOW**2)+3*l/LOW
    require(phi < trial, "Gauss dipole")
    mean = 4/(neutral.WMIN*MIN**2)
    harmonic = Q("2.348")*(phi/2+Q(".867")*(l+K/(6*LOW**2))
                           + Q(".817")*(n+K/(2*LOW**2)))
    e = (D+B)*T+L*T**2
    require(e < Q(".006") and 20+12*e < Q("20.1") and Q("2.348")+e < Q("2.36"),
            "common leg error")
    radial = 3*P**2*(1+3*ETA)/4+67*MU/(neutral.WMIN*MIN)+Q(9, 2)*ETA**2*(1+ETA)
    require(G**2*T*radial < ETA, "radial bound")
    current = K*Q(3, 8)*Q("20.1")*((D+B)*T**2/2+L*T**3/3)
    spatial = 3*HIGH**2*(2*ETA+3*ETA**2)*P
    angular = (6*ETA*P+K*MU*R*67/(2*LOW**2))/(1-3*ETA)
    energy = G*(current+T*(spatial+HIGH*angular))
    require(energy < Q(".00075"), "neutral residual")
    residual = Q("1.415")*energy/LOW
    require(mean+harmonic+residual < P, "potential sum")
    return mean, harmonic, residual


def remainder(extra=Q(0)):
    """Bound the two charge sectors separately while evolving one photon."""
    extra = Q(extra)
    require(0 <= extra <= EXTRA, "additional conserved photon current integral")
    mean, harmonic, residual = potentials()
    base = Q("2.348")*mean+Q("1.76")*harmonic+Q("2.5")*residual
    error = 3*Q(3, 8)*P*Q(".0064")+MU*R*ETA*Q("2.52")+DRIFT*Q(".0004")
    occ, holes = Q(".000112"), Q(".00033")
    require(base/8+error < occ and 3*base/8+error < holes, "charged leg forcing")
    require(Q("2.348")*DRIFT < D and Q("2.5")+3*Q(".006") < Q("2.52"),
            "first mass iterate and full multiplier")
    f = _integral([Q(".00001")/300, Q("20.1")*(B+D)/300, Q("20.1")*L/300])
    f[0] = Q("5e-9")+extra/300
    a = Q(".0093")
    rates = [occ, MU*R*D+Q(".0012")*a, MU*R*L+Q("1.8")*a*(B+D), Q("1.8")*a*L, Q(0)]
    z = _integral([v+Q("2.52")*u for v, u in zip(rates, _integral(f))])
    require(_at(z, T)+(holes-occ)*T < B*T and _at(z, FIRST) < Q(".000007")
            and _at(z, T) < Q(".000122"), "full and occupied remainders")
    return _at(z, FIRST), _at(z, T)


def faces(extra=Q(0)):
    """One-sided bounds for the first mass response at the two time faces."""
    early, late = remainder(extra)
    start = DRIFT*(FIRST**2+SIDE*FIRST)/2
    # Only distances below pi/8 can give positive response to a negative drift.
    stop = (DRIFT*(Q(22, 56)**2+SIDE*T)+MU*(R-1)*T*T)/2
    require(stop < Q(".000021") and start < Q(".0000004"), "signed mass estimates")
    wide = SIDE+Q("5e-8")
    pivot = Q(".499")*(2*FIRST-wide-(2*FIRST-wide)**3/6)-L*T*T-D*T-late
    require(pivot > Q(".05"), "opposite spin pivot")
    lost = late**2/pivot+MU**2/3*T*(L*T*T+D*T)
    interp = Q(".011")*SIDE/24
    left = Q(".000021")-Q(".0000005")-interp-start-early-lost
    right = Q(".000203")-Q(".000038")-Q(".0000023")-interp-stop-late-lost
    side = Q(".00149")-Q(".00042")-Q(".045")/100-D*T-late-lost
    require(min(left, right, side) > Q(".00001"), "four signed faces")
    return left, right, side


def audit(cycle, recovery, restoration, induction, parent, finite):
    saved = neutral.audit(cycle, recovery, restoration, induction, parent, finite)
    require(Q(cycle["results"]["rank"]["angle_offset_at_most"]) == SIDE, "same rectangle")
    faces(EXTRA)
    return {
        "scope": "conditional rank obstruction with spatial photon, neutral vector and scalar",
        "assumptions": saved["assumptions"], "abs_s_at_most": saved["abs_s_at_most"],
        "radius_ratio_at_launch": "1", "radius_ratio_between_inclusive": ["0.57", "1.033"],
        "log_radius_total_variation_at_most": "1.2", "through": "0.8",
        "neutral_potentials_norm_sum_below": "0.0005", "scalar_modulus_error_below": "0.000003",
        "occupied_remainder_at_end_below": "0.000122",
        "late_real_first_mass_response_below": "0.000021",
        "rank_loss_interval_open": saved["rank_loss_interval_open"],
        "upper_block_rank_loss_with_neutral_feedback": True,
        "robustness": {"extra_conserved_photon_current_integral_at_most": "0.0004",
                       "extra_initial_charge_zero": True, "additional_neutral_source": False,
                       "same_rank_loss_interval": True},
        "parent_width_to_radius_law_proved": False, "winding_after_zero_determined": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
