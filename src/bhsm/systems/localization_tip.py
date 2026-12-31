"""Material variation for neutral angular separation on the saved fractional caps."""
import numpy as np

from . import localization_field as lf, renewal_profile as pr, return_contact as rc
from .gap_metric import require


def indicial(n, a):
    """Regular potential power of a mean-zero scalar harmonic near a shrinking orbit."""
    require(n >= 1 and a > 0., "positive angular gap")
    return 2*n*(n+2)/(np.sqrt((a+2)**2+4*n*(n+2))+a+2)


def reaction(F, s, field_squared, source_slope, N, zeta):
    """Fixed-charge derivative and extra derivative for Q=P Y with fixed Y.

    Potential convention: Gauss operator applied to Phi is Q/N.
    field_squared includes both normal and principal angular derivatives.
    source_slope is the Haar pairing of Y with d_x Phi.
    """
    fixed = N*F*s**3*field_squared/zeta
    tied = -(15/8)*(1-F*F)**2*source_slope/zeta
    return fixed, tied


def moment_bound(sol):
    """Conditional estimate using continuum envelopes checked only at the cap nodes."""
    pat = sol.contact
    h = pat.samples()[0]
    ratio = sol.material.density/np.cos(pat.caps.x)**pr.K
    N = rc.radial.CAP*pat.r*pat.ratio
    _, inner, ni = lf.coefficients(2)
    _, outer, no = lf.coefficients(2, outside=True)
    Y = np.sqrt(ni+no)  # disjoint supports
    d = outer-inner
    tail = Y*Y-d@d
    require(abs(d[0]) < 1.e-12 and tail >= 0., "neutral normalized packets")
    # Z bounds sqrt(3) ||Y||_{-1} by the first two degrees and Parseval.
    Z = np.sqrt(d[1]**2+3*d[2]**2/8+3*tail/15)
    lo, hi, gap = 1.04, 1.105, 2.90
    require(lo <= min(ratio) and max(ratio) <= hi and 3/np.max(h)**2 >= gap,
            "sampled material and metric envelopes")
    require(N >= 225. and pat.ratio >= 1.09 and Y <= 5.10 and Z <= 3.76,
            "electric normalization and angular bounds")
    b = pr.A*hi/lo
    require(np.sqrt(gap) > b/2, "coercive inverse-label test")
    W = 3.76*np.sqrt((15/8)*hi)/(np.sqrt(gap)-b/2)
    U = (15/8)*hi**5*np.sqrt(8/105)
    fixed, extra = W**2/(225*1.09), W*5.10*U/(225*1.09)
    return dict(
        density_ratio_sampled=[round(min(ratio), 8), round(max(ratio), 8)],
        angular_gap_sampled_floor=round(3/np.max(h)**2, 8),
        continuum_envelopes_certified=False,
        assumed_ratio_range=[lo, hi], assumed_gap_floor=gap,
        angular_l2=round(Y, 9), scaled_dual_upper_estimate=round(Z, 9),
        fixed_charge_abs_upper=float(np.ceil(fixed*1.e6)/1.e6),
        additional_tied_abs_upper=float(np.ceil(extra*1.e6)/1.e6),
        combined_abs_upper=float(np.ceil((fixed+extra)*1.e6)/1.e6))


def audit(differential, sol):
    saved = differential["results"]["material"]
    previous = saved["after_moment_cancellation"]
    u, a = pr.K/2, pr.A
    require(abs(u-previous["angle_power"]) < 1.e-9 and previous["net"] < 0.
            and abs(pr.K*(pr.K+a)-4) < 1.e-12, "saved polar balance")
    gamma = 8*u-4
    beta = indicial(1, a)
    forced = (3*a-1)-(a+1)
    needed = (gamma-2)/2
    weight = a+gamma
    source_power = 2*(3*a-1)-weight-a-1
    require(0. < gamma < 2. and needed < 0. < beta < forced,
            "regular potentials miss the pressure power")
    require(abs(source_power-5) < 1.e-12 and 3*a-2 < source_power,
            "finite absolute angular energy controls the weighted source")
    moment = moment_bound(sol)
    require(moment["combined_abs_upper"] < saved["cap_moment"]["sum"],
            "electric correction smaller than the saved moment under the envelopes")
    return dict(
        status="conditional material test for angular Gauss response",
        assumptions=["zero angular mean of the signed charge at every depth",
                     "saved metric and fractional material branch, finite electric energy",
                     "fixed source or fixed angular contrast carried by the normalized label",
                     "unchanged remaining loads in the comparison to the saved moment"],
        saved_moment=saved["cap_moment"]["sum"], moment=moment,
        saved_quartic_coefficient=previous["net"],
        powers=dict(required_primitive=round(gamma, 10),
                    required_field=round(needed-1, 10),
                    required_potential=round(needed, 10),
                    regular_dipole=round(beta, 10), forced_potential=round(forced, 10),
                    dipole_fixed_primitive=round(2*beta+2, 10),
                    dipole_extra_tied_primitive=round(2*a+beta, 10),
                    multiplier=round(weight, 10), source_weight=round(source_power, 10)),
        electric_pressure_sufficient=False, stationary_solution_demonstrated=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
