"""Conditional four-leg transport with a nonzero transverse forcing history.

See docs/parent_slip.md. The preparation and spatial winding are checked
separately in the excited-state calculation. Bounds are scaled by slip angle.
"""
from fractions import Fraction as Q
from math import comb, factorial

from .gap_metric import fmt, require

BAND = (Q("2.51"), Q("2.5"), Q("20.1"))
RMS = (Q("1.5"), Q(1), Q(12))
ANGLE = Q(1, 10000)
PERIODS = 4


def envelope(T, p, w, N, order=26):
    """Bound y(T) with y'=p(w+Ny)/900+(p/600) integral(w+Ny), y(0)=0.

    For z=1+(N/w)y, z=1+(bI+cI^2)z, with I the time integral.
    Sum all paths up to the chosen order and bound the positive remainder.
    """
    require(T > 0 and min(p, w, N) > 0 and order > 0, "positive Volterra constants")
    B, C = p*N*T/900, p*N*T**2/600
    total = sum(comb(j, k)*B**(j-k)*C**k/factorial(j+k)
                for j in range(1, order+1) for k in range(j+1))
    ratio = (B+C)/(order+2)
    require(ratio < 1, "increase Volterra order")
    tail = (B+C)**(order+1)/factorial(order+1)/(1-ratio)
    return w*(total+tail)/N


def audit(finite):
    """Verify arithmetic implications of the excited branch source estimates."""
    screened = finite["results"]["screened"]
    mu = Q(screened["mu0"])
    weight = Q(finite["results"]["transport"]["analytic_weight"])
    require(Q(".00044") < mu < Q(".00045") and Q(screened["q_squared_over_Z"]) == Q(1, 16)
            and weight == Q(21, 20), "saved scale and analytic norm")
    require(Q(1, 32)/Q(314, 100)**2 < Q(1, 300), "Maxwell source ceiling")
    band, rms = envelope(PERIODS, *BAND), envelope(PERIODS, *RMS)
    band_limit, rms_limit = Q(".14"), Q(".029")
    error = band_limit*ANGLE
    require(5*weight**2 < BAND[1]**2 and Q(5, 2)+3*error < BAND[0]
            and 20+12*error < BAND[2] and 8*Q("1.42")+4*error < RMS[2]
            and Q("1.42")**2 > 2, "four-leg feedback")
    require(band < band_limit and rms < rms_limit, "error ceiling")
    # Two moving columns, hence operator norm <= sqrt(2) times the leg error.
    require(mu/20-Q("1.42")*error > Q("2e-6"), "conditional two-column margin")
    signal = Q(".99")/2-RMS[2]*rms_limit
    gauss = signal**2/(6*32*Q(22, 7)**2)
    require(signal == Q(".147") and gauss > Q("1e-5"), "signed dipole and field floor")
    # The radius budget 1/64 includes the stricter 1/128 preparation.
    eps = Q(1, 64)
    trace = ANGLE**2/(7200*mu)+8*rms_limit*ANGLE*(1+eps+2*PERIODS*eps)
    require(trace < Q(1, 37000), "mean trace drift")
    return {
        "status": "conditional all-mode transport on a prescribed breathing round metric",
        "assumptions": [
            "two occupied and two subtracted legs, one common Maxwell field",
            "free density per leg is one plus a first harmonic, sup spinor norm at most sqrt(2)",
            "free signed first harmonic amplitude in [0.99 delta, delta]",
            "free signed spatial current band degree at most one with magnitude at most delta",
            "zero initial free transverse data, Gauss solved at launch",
            "constant physical mass, relative sinusoidal radius excursion at most 1/64",
        ],
        "cycles": PERIODS, "offset_interval": "(0,1/10000]",
        "transverse_memory_included": True,
        "band_and_rms_majorants_for_display": [fmt(float(t)) for t in (band, rms)],
        "band_error_per_offset_below": "0.14", "rms_error_per_offset_below": "0.029",
        "minimum_singular_value_above_if_free_above_mu0_over_20": "0.000002",
        "charge_first_harmonic_rms_per_offset_above": "0.147",
        "R_longitudinal_energy_per_offset_squared_above": "0.00001",
        "absolute_change_R_pressure_trace_over_mu0_below": "1/37000",
        "infinite_time_stability_proved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
