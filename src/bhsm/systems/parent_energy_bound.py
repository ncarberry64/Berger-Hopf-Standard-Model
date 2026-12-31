"""Phase-area inequalities for a matched parent with an additive optical pair."""
from fractions import Fraction as Q

from .gap_metric import require
from .lepton_optical import scales

POWER = 5
ORDERS = (12, 20)
X_MAX = Q(2)
GAP = Q("6.48")
V_MAX = Q("0.01406")
A_MAX = Q("0.01988")


def _rounded(value):
    return float(f"{float(value):.12g}")


def _up(value):
    """Round an exact positive rational bound upward on a decimal grid."""
    return -((-value*10**9)//1)/10**9


def _pi_lower():
    """Machin identity with alternating series tails of the indicated signs."""
    def atan(n, terms):
        return sum(Q((-1)**j, (2*j+1)*n**(2*j+1)) for j in range(terms))

    lower = 16*atan(5, 6)-4*atan(239, 3)
    require(lower > Q("3.14159"), "lower bound for pi")
    return lower


def spatial_bounds(stiffness):
    """Uniform estimates for all normalized columns of both retained spaces."""
    require(stiffness > 0, "positive Maxwell stiffness")
    coupling = 1/(2*_pi_lower()**2*Q(stiffness))
    root_two = Q("1.41422")
    require(root_two**2 > 2, "upper bound for square root")
    last = 2*max(ORDERS)+POWER+2
    harmonic = sum(Q(1, j) for j in range(1, last+1))
    require(coupling*harmonic < V_MAX and root_two*coupling*harmonic < A_MAX,
            "retained Maxwell bounds")
    k = POWER+Q(3, 2)
    require(k > A_MAX and (k-A_MAX)**2-V_MAX**2 > GAP**2 and GAP > V_MAX,
            "positive stationary energy floor")

    # The first two distinct absolute free levels are k and k+1.
    low, high = Q("6.81"), Q("7.77")
    require(low**2 > k**2+X_MAX**2 and high**2 > (k+1)**2+X_MAX**2,
            "free level upper bounds")
    delta = V_MAX+A_MAX
    separation = (2*k+1)/(low+high)
    require(separation > 2*delta, "simple positive line")
    contraction = 2*root_two*delta/(separation-2*delta)
    require(contraction < Q(".108"), "projective contraction")
    return dict(spatial_power=POWER, upper_orders=list(ORDERS), max_field_count=last,
                stiffness=float(stiffness), scalar_ceiling=float(V_MAX),
                magnetic_ceiling=float(A_MAX), spatial_gap_floor=float(GAP),
                contraction_ceiling=_up(contraction), contraction_mR_max=float(X_MAX))


def ratio_bound(light_over_heavy, max_heavy_x):
    """Sharpen the general Lipschitz bound if the lighter sublevel is confined."""
    t, x = Q(light_over_heavy), Q(max_heavy_x)
    require(0 < t < 1 and 0 < x <= X_MAX, "ordered positive slots and controlled radius")
    return 1+(x*x*(1-t*t)/2+x*V_MAX*(1-t))/GAP**2


def _comparison(tree, ref):
    """Necessary conditions from the archived ratios after fixing the bounds."""
    a, b = Q(tree["e_tau"]), Q(tree["mu_tau"])
    e, m = Q(ref["e_tau"]), Q(ref["mu_tau"])
    require(0 < a < b < 1 and 0 < e < m < 1, "ordered lepton ratios")
    r, target = b/a, m/e
    required_slope = (target-1)/(r-1)
    # M_f = K times the archived post-comparison weight if both ratios hold.
    # M_tau-M_mu <= 2(1-b) bounds the common scale K in tree tau units.
    floor_factor = e*(1-b)/(a*(1-m))
    require(0 < floor_factor < 1/required_slope < 1, "archived hierarchy exceeds ceiling")
    return dict(empirical_reference="Operation Muon frozen post-comparison ratios",
                used_for_selection=False, target_mu_e=_rounded(target),
                ceiling_relative_error=_rounded(r/target-1),
                required_mean_slope_over_two_if_floor_holds=_rounded(required_slope),
                max_e_excess_over_twice_mass_if_slope_holds=_up(1/required_slope),
                max_e_excess_over_twice_mass_with_tau=_up(floor_factor))


def audit(electron, muon):
    """Read the saved normalizations. No cycle or eigenstate is solved here."""
    stiffness = Q(electron["results"]["hopf"]["local_static"]["kinetic_control_Z"])
    bounds = spatial_bounds(stiffness)
    scales(electron, muon)  # Verify retained slots, locked weights and projection guards.
    family = muon["family"]
    t = Q(family["e_tau"])/Q(family["mu_tau"])
    short = ratio_bound(t, X_MAX)
    require(1 < short < 1/t, "stronger bounded-radius result")
    return dict(status="conditional theorem for conservative action matching",
                assumptions=["common canonical radial sector, clock and enclosed phase area",
                             "positive compensated pair adds H(mR)/R to the same empty generator",
                             "common smooth stationary branch across both masses",
                             "linked contraction proved for mR at most two in the stated orders",
                             "no inference of matching angular recoil or physical charge"],
                linked=bounds, general_mu_e_ceiling=_up(1/t),
                mu_e_ceiling_if_mu_R_at_most_two_on_e_sublevel=_up(short),
                empirical_reference="archived ratios only in comparison",
                relative_error=None, comparison=_comparison(family, muon["post_comparison"]),
                physical_prediction=False, physical_mass_derived=False,
                matching_sector_derived=False, continuum_limit_proved=False)
