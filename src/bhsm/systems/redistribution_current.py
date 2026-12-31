"""Inverse Maxwell calculation for a closed field excursion, not a new material law.

See docs/redistribution_current.md. Bounds use the existing massive free
comparison and the responding neutral sector. No coupled trajectory is fitted.
"""
from fractions import Fraction as Q
from math import cos, pi, sin

from .gap_metric import require
from . import redistribution_neutral as neutral

FIRST = 12
EPS = Q(1, 128)
MU, K = neutral.MU, neutral.K
PI_LOW, PI_HIGH = Q("3.14"), Q(22, 7)
LEG = Q(".00020")
ETA = Q("1e-7")
POT = Q(".00014")


def components(tau, count, polarization, dipole):
    """Coefficients in the (gradient, coexact) basis of the total field.

    Returns A, displacement, magnetic induction, density coefficient and
    current. Polarization here is a transverse field amplitude.
    """
    require(isinstance(count, int) and count > 0 and abs(polarization) <= .5 and 0 < dipole <= 1,
            "positive harmonic and admissible polarization")
    lam = 1/(32*pi*pi)
    c = 4*lam*dipole/3
    w = 2*pi*count
    x = w*tau
    A = (c*sin(x)/w, c*polarization*(sin(x)-sin(2*x)/2)/w)
    D = (-c*cos(x), -c*polarization*(cos(x)-cos(2*x)))
    B = (0., -3*A[1])
    rho = -3*D[0]/lam
    current = (-c*w*sin(x)/lam, (9*A[1]-c*polarization*w*(sin(x)-2*sin(2*x)))/lam)
    return A, D, B, rho, current


def band_bounds():
    """Unit interval version of the neutral estimates, using the new leg bound."""
    low, high = Q(53), Q(56)
    W = neutral.WMIN
    tv = 2*EPS
    growth = 1/(1-tv)
    require(low**2 < 2*W*(1-EPS)**2/(60*PI_HIGH**2)
            and high**2 > K*neutral.WMAX*(1+EPS)**2/4
            and K > 2/(15*PI_LOW**2), "neutral scales")
    c1, c2 = Q("2.26"), Q("3.82")
    sigma = Q("1.01")
    require(c1**2 > 5*sigma**2 and c2**2 > 14*sigma**4
            and Q("2.5")**2 > Q(28, 5)*sigma**2,
            "band constants")
    mean = 4/(W*(1-EPS)**2)
    long = growth*(K/6+K/6*(1+2*tv)/low+2*tv*Q(".000006"))
    p = (K/2+3*long)/low**2
    ell = long/low+K/6/low**2
    n = growth*K/2*(1+2*tv)/low**2+K/2/low**2
    gnorm, hnorm = Q(".867"), Q(".817")
    require(p < Q(".000006") and gnorm**2 > Q(3, 4) and hnorm**2 > Q(2, 3),
            "longitudinal oscillator")
    require(12*(c1+LEG)**2 < 67 and 20+12*LEG < Q("20.1"), "signed sources")
    radial = 3*POT**2*(1+3*ETA)/4+67*MU/(W*(1-EPS))+Q(9, 2)*ETA**2*(1+ETA)
    require(growth**2*radial < ETA, "positive modulus and radial energy")
    vector = growth*(K*Q(3, 8)*Q("20.1")*LEG+3*high**2*(2*ETA+3*ETA**2)*POT
                     + high*(6*ETA*POT+K*MU*(1+EPS)*67/(2*low**2))/(1-3*ETA))
    residual = Q("1.415")*vector/low
    require(Q("1.415")**2 > 2 and mean+c1*(p/2+ell*gnorm+n*hnorm)+residual < POT,
            "full neutral potential")
    return c1, c2, mean, p, n, residual


def rank_bound(count=FIRST):
    """Off-resonant estimate uniform in location, time and occupied input spin."""
    require(isinstance(count, int) and count >= FIRST, "outside sufficient frequency range")
    c1, c2, mean, p, n, residual = band_bounds()
    omega = 2*PI_LOW*count
    v = Q(".00423")
    f, h = Q(".958"), Q(".409")
    require(1/(24*PI_LOW**2) < v and f*f > Q(3, 4)+Q(1, 6) and h*h > Q(1, 6),
            "field norms")
    require(Q("2.501")**2 > Q("2.5")**2+MU**2
            and Q("3.501")**2 > Q("3.5")**2+MU**2 and Q("6.01")**2 < 37,
            "energy differences")
    A = c1*v*(f+h/2)/omega
    photon = 2*c2*v*(f/(omega**2-37)+h/(4*omega**2-37))
    rest = MU*(EPS+(1+EPS)*ETA)
    turnover = 3*(A+Q(3, 8)*POT+rest)*LEG
    all_legs = photon+Q("2.5")*(rest+Q(3, 8)*POT)+turnover
    require(all_legs < LEG, "simultaneous leg bootstrap")
    # Refine only the occupied pair. No factor sqrt(2) for a bound
    # uniform in all unit spin combinations at the input.
    m = Q(".126")
    require(Q(1, 8)+MU/6 < m, "positive free rest vector coupling")
    neutral_leg = (m*(Q("1.415")*mean+c2*(p/2+Q(".817")*n
                   +Q(".867")*(1+Q("6.01")+2*(2*EPS))*p/3))
                   +Q(3, 8)*Q("2.5")*residual)
    drift = Q("1.415")*MU*EPS/2+Q("2.5")*MU*(1+EPS)*ETA
    error = photon+turnover+neutral_leg+drift
    gap = Q(".00044")*(Q(".266")-(2+2*MU)/30)/(4*Q("1.001"))
    require(photon < Q("6.1e-6") and error < Q("1.9e-5") and gap-error > Q("2.5e-6"),
            "both occupied blocks remain invertible")
    return photon, error, gap-error


def audit(cycle, recovery, restoration, induction, parent, finite):
    require(cycle["results"]["rank"]["upper_block_rank_loss_within_budget"]
            and cycle["results"]["rank"]["abs_s_at_most"] == "mu0/30"
            and recovery["results"]["finite_time"]["margin"]["relative_degree"] == -1
            and recovery["results"]["scalar"]["longitudinal_energy_ratio"] == "16/15"
            and neutral.WMIN < Q(recovery["results"]["scalar"]["W_over_R0"]) < neutral.WMAX
            and restoration["results"]["weights"]["weight_parameter"] == "s = 2 p_low - 1"
            and parent["results"]["antipodal"]["phase_on_both_deficits"] == "pi"
            and Q(".00044") < Q(induction["mu0"]) == Q(finite["results"]["screened"]["mu0"]) < MU
            and Q(finite["results"]["screened"]["q_squared_over_Z"]) == Q(1, 16),
            "saved preparation and energy conventions")
    rank_bound()
    require(Q(1, 2)+Q(2, 9)*(1+Q(45, 8)/(2*PI_LOW*FIRST)**2) < Q(".723"),
            "cycle mean of conformal photon stress")
    speed = Q(".999999")
    require((1-MU**2)*(1-(MU/30)**2) > speed
            and speed*2*PI_LOW*FIRST-4 > 71, "extra current requirement")
    require(speed-(1-Q(1, 2)+Q(1, 24)+MU**2/4)-4*(LEG+LEG**2) > Q(".45"),
            "charge still in the surroundings")
    return {
        "scope": "inverse total Maxwell field with an additional conserved electric current",
        "assumptions": ["same initial spinors, scalar and Maxwell data, additional current initially zero",
                        "integer harmonics of the prescribed unit breathing cycle, fixed temporal gauge",
                        "round amplitude from 0 to 1/128, full neutral difference and modulus response",
                        "extra source contributes no difference charge, scalar source or other operator"],
        "first_sufficient_harmonic": FIRST, "transverse_amplitude_abs_at_most": "1/2",
        "abs_s_at_most": "mu0/30", "time_closed": ["0", "1"],
        "all_legs_analytic_error_below": "0.00020",
        "occupied_pair_operator_error_below": "0.000019",
        "both_block_least_singular_values_above": "0.0000025",
        "relative_degree_throughout_inverse_test": -1, "field_returns": True,
        "mean_conformal_photon_trace_over_launch_inclusive": ["0.5", "0.723"],
        "peak_extra_current_projection_abs_above": "71",
        "extra_charge_dipole_at_one_above": "0.45",
        "extra_current_supplied_by_parent": False, "complete_recovery": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
