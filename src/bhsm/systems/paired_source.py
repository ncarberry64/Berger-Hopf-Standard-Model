"""Matched finite-rank occupations on the positive n=0 round-slice harmonic."""
from fractions import Fraction as Q
from math import isqrt

from . import slice_current, slice_stress
from .phase_bounds import check, val

CHARGE = slice_current.CHARGE


def _pure(b, db):
    b, db = tuple(map(val, b)), tuple(map(val, db))
    check(len(b) == len(db) == 3 and sum(x*x for x in b) == 1,
          "one normalized two-component leg required")
    check(sum(x*y for x, y in zip(b, db)) == 0, "unphysical tangent")
    return b, db


def pair(m, p, rho, dm, dp, drho):
    """Swap orthogonal projectors on the SAME spinor. Include neither spin sum nor sea twice."""
    m, p, dm, dp = map(val, (m, p, dm, dp))
    check(p > 0, "positive curl sector required")
    b, db = _pure(rho, drho)

    def branch(sign):
        args = m, p, tuple(sign*x for x in b), dm, dp, tuple(sign*x for x in db)
        em = slice_current.lowest(*args)
        return {
            **slice_stress.stress(*args),
            "charge": em["charge"], "d_charge": em["d_charge"],
            "current": em["positive_curl_projection"],
            "d_current": em["d_positive_curl_projection"],
            "slope": em["current_slope"], "d_slope": em["d_current_slope"],
            "field_source": em["source_per_curl_amplitude"],
            "d_field_source": em["d_source_per_curl_amplitude"],
        }

    occupied, reference = branch(1), branch(-1)
    row = {key: value-reference[key] for key, value in occupied.items()}
    check(all(row[key] == 0 for key in ("charge", "flux", "d_charge", "d_flux")),
          "cancel total charge and Killing momentum")
    check(CHARGE*row["trace"] == p*row["current"] and
          CHARGE*row["d_trace"] == p*row["d_current"] + dp*row["current"],
          "current-stress mismatch")
    check(row["energy"]-row["trace"] == m*row["mass_source"] and
          row["d_energy"]-row["d_trace"] == m*row["d_mass_source"] + dm*row["mass_source"],
          "missing mass work")
    # V is the physical slice volume. These are V times density variations.
    for key in ("current", "energy", "trace"):
        row["V_d_"+key+"_density"] = row["d_"+key]+3*dp*row[key]/p
    return row


def invert(row):
    """Recover positive p and m^2, and both variations, from relative source coefficients.

    The signed spin/field convention and structural charge normalization are fixed.
    Only appropriate for a pure occupation swap. A mixed state can imitate another mass.
    """
    def observation(key):
        return val(row[key]), val(row["d_"+key])

    e, de = observation("energy")
    pi, dpi = observation("trace")
    j, dj = observation("current")
    slope, dslope = observation("slope")
    check(j != 0, "a zero current blocks this joint radius and tangent recovery")
    p = CHARGE*pi/j
    check(p > 0, "wrong curl sector or source sign")
    dp = (CHARGE*dpi-p*dj)/j
    mx, dmx = (e-pi)/2, (de-dpi)/2
    my, dmy = slope/(4*CHARGE), dslope/(4*CHARGE)
    z, dz = j/(2*CHARGE), dj/(2*CHARGE)
    den = 1-z*z
    check(den > 0, "unresolved transverse leg or wrong current normalization")
    mass2 = (mx*mx+my*my)/den
    check(mass2 > 0, "positive mass required")
    dmass2 = 2*(mx*dmx+my*dmy+mass2*z*dz)/den
    return {
        "momentum": p, "d_momentum": dp, "mass_squared": mass2,
        "d_mass_squared": dmass2, "d_log_mass": dmass2/(2*mass2), "d_log_radius": -dp/p,
        "mass_times_x": mx, "mass_times_y": my, "z": z, "inverse_purity_factor": 1/den,
    }


def reinstate(row):
    """Recover a rational leg for exact replay when the inverse has rational mass."""
    inv = invert(row)
    s = inv["mass_squared"]
    m = Q(isqrt(s.numerator), isqrt(s.denominator))
    check(m*m == s, "mass is not rational, use the squared result")
    h = inv["d_log_mass"]
    x, y = inv["mass_times_x"]/m, inv["mass_times_y"]/m
    dx = (row["d_energy"]-row["d_trace"])/(2*m)-h*x
    dy = row["d_slope"]/(4*CHARGE*m)-h*y
    return (m, inv["momentum"], (x, y, inv["z"]), h*m, inv["d_momentum"],
            (dx, dy, row["d_current"]/(2*CHARGE)))


def mixed(energy, trace, current, slope, curvature, log_mass_rate):
    """Infer m^2 for two complementary occupations without assuming saturation.

    All readings refer to the same polarized number difference and fixed
    harmonic. The rate is d(log m)/d proper time, not a parameter derivative.
    """
    e, pi, j, dj, ddj, h = map(val, (energy, trace, current, slope, curvature, log_mass_rate))
    check(j != 0, "zero current cannot resolve the mass by this inverse")
    p = CHARGE*pi/j
    mass2 = (4*p*CHARGE*(e-pi) + h*dj-ddj)/(4*j)
    check(p > 0 and mass2 > 0, "incompatible curvature or sector")
    length2 = ((e-pi)**2/4 + (dj/(4*CHARGE))**2)/mass2 + (j/(2*CHARGE))**2
    check(length2 <= 1, "occupation violates positivity")
    return {"momentum": p, "mass_squared": mass2, "bloch_norm_squared": length2}


def audit():
    """Two admissible instantaneous relative sources with the same current and stress."""
    # At the first point E-Pi=6, z=4/5. A different mass can move the unseen phase.
    zero = (0, 0, 0)
    a = pair(5, 3, (Q(3, 5), 0, Q(4, 5)), 0, 0, zero)
    b = pair(Q(25, 4), 3, (Q(12, 25), Q(9, 25), Q(4, 5)), 0, 0, zero)
    keys = ("charge", "flux", "current", "energy", "trace")
    check(all(a[k] == b[k] for k in keys) and a["slope"] != b["slope"],
          "phase ambiguity control")
    # Half occupation contrast, m=10, x=3/10, z=2/5, p=3. A pure swap
    # can duplicate its instantaneous stress, current and slope at a smaller m.
    diluted = pair(10, 3, (Q(3, 5), 0, Q(4, 5)), 0, 0, zero)
    diluted = {k: v/2 for k, v in diluted.items()}
    curvature = 4*CHARGE*10*(2*3*Q(3, 10)-2*10*Q(2, 5))
    comparison = mixed(diluted["energy"], diluted["trace"], diluted["current"],
                       diluted["slope"], curvature, 0)
    apparent = invert(diluted)["mass_squared"]
    check(comparison["mass_squared"] == 100 and comparison["bloch_norm_squared"] == Q(1, 4)
          and apparent != 100, "lost purity control")
    return {
        "scope": "neutral occupation contrasts, dimensionless controls in structural charge units",
        "dilution_control": {"apparent_mass_squared_if_pure": str(apparent),
                             "current_curvature": str(curvature),
                             **{k: str(v) for k, v in comparison.items()}},
        "identical_instantaneous": {k: str(a[k]) for k in keys},
        "proper_current_slopes": [str(t["slope"]) for t in (a, b)],
        "inferred_mass_squared": [str(invert(t)["mass_squared"]) for t in (a, b)],
        "interacting_state_selected": False, "physical_prediction": False,
    }
