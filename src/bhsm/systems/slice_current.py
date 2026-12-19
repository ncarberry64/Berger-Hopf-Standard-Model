"""Exact polarized sources in structural charge units on the intrinsic lepton block.

The n=0 coexact source and the continuous tangent-frame vertex are different
experiments. Neither normalizes the photon or selects a physical state.
"""
from fractions import Fraction as Q

from .phase_bounds import check, val

CHARGE = Q(-1)


def _triple(row):
    check(isinstance(row, (tuple, list)) and len(row) == 3, "three Pauli entries required")
    return tuple(map(val, row))


def current(m, p, rho, dm, dp, drho):
    """One occupied, trace-one left/right matrix and a two-sided variation.

    In the oriented frame alpha_i=Z x sigma_i, right is Z=+1. The longitudinal
    entry is a signed spin-axis coefficient, not a gauge longitudinal mode.
    All currents here include the spatial integral against the spin direction.
    The slope is a proper-time derivative for free H=mX+pZ in the fixed frame.
    """
    m, p, dm, dp = map(val, (m, p, dm, dp))
    check(m > 0 and p != 0, "require positive mass and nonzero signed slice momentum")
    x, y, z = _triple(rho)
    dx, dy, dz = _triple(drho)
    r2 = x*x+y*y+z*z
    check(r2 <= 1, "nonpositive occupation matrix")
    check(r2 < 1 or x*dx+y*dy+z*dz == 0, "pure state tangent changes norm")
    left, right = (1-z)/2, (1+z)/2
    t, h = -left/2, -left/2-right
    jt, jh = left/2, left/2-right
    dt, dh, djt, djh = dz/4, -dz/4, -dz/4, -3*dz/4
    check(t+h == CHARGE and dt+dh == 0 and jt+jh == CHARGE*z
          and djt+djh == CHARGE*dz, "neutral projection")
    return {
        "charge": t+h, "d_charge": dt+dh, "longitudinal": jt+jh, "d_longitudinal": djt+djh,
        "t3_charge": t, "d_t3_charge": dt, "y_charge": h, "d_y_charge": dh,
        "t3_current": jt, "d_t3_current": djt, "y_current": jh, "d_y_current": djh,
        "current_slope": 2*CHARGE*m*y, "d_current_slope": 2*CHARGE*(dm*y+m*dy),
    }


def lowest(m, p, rho, dm, dp, drho):
    """n=0 only. Project the current on its own unit Killing field and on curl +2/R.

    Fixed signed level, spin orientation and homogeneous frame. The fixed-time
    source conjugate to B=(curl A) along K uses A=sign(p)*R*B/2 along K.
    """
    m, p, dm, dp = map(val, (m, p, dm, dp))
    row = current(m, p, rho, dm, dp, drho)
    j, dj = row["longitudinal"], row["d_longitudinal"]
    coeff = 3/(4*p)
    return {
        **row, "curl": 1/coeff, "d_curl": 4*dp/3,
        "positive_curl_projection": j if p > 0 else Q(0),
        "d_positive_curl_projection": dj if p > 0 else Q(0),
        "source_per_curl_amplitude": coeff*j,
        "d_source_per_curl_amplitude": coeff*(dj-j*dp/p),
    }


def recover(m, p, m_rate, j, slope, curvature):
    """Invert the integrated current and two time derivatives on a single polarized mode."""
    m, p, m_rate, j, slope, curvature = map(val, (m, p, m_rate, j, slope, curvature))
    check(m > 0 and p != 0, "singular current reconstruction")
    z = j/CHARGE
    y = slope/(2*m*CHARGE)
    x = (curvature/CHARGE-2*m_rate*y+4*m*m*z)/(4*m*p)
    check(x*x+y*y+z*z <= 1, "incompatible with trace-one occupation")
    return x, y, z


def breit(m, p, energy, dm, dp, density, spin, d_density, d_spin):
    """Recover real form factors and changes on a local spacelike Breit ray.

    Input density and Im J_y include CHARGE. External legs have unit norm.
    Direction x, spin up along z, incoming -p, outgoing +p. Derivatives follow
    the changing transfer. Only the two stated tensors may contribute here.
    """
    m, p, e, dm, dp = map(val, (m, p, energy, dm, dp))
    t, s, dt, ds = (val(v)/CHARGE for v in (density, spin, d_density, d_spin))
    check(m > 0 and p > 0 and e > 0 and e*e == m*m+p*p, "positive nonzero Breit shell required")
    de = (m*dm+p*dp)/e
    ge, gm = e*t/m, e*s/p
    dge = (de*t+e*dt-dm*ge)/m
    dgm = (de*s+e*ds-dp*gm)/p
    tau = (p/m)**2
    dtau = 2*tau*(dp/p-dm/m)
    f2 = (gm-ge)/(1+tau)
    df2 = (dgm-dge-dtau*f2)/(1+tau)
    return {"F1": gm-f2, "F2": f2, "d_F1": dgm-df2, "d_F2": df2}


def _text(data):
    return {name: str(value) for name, value in data.items()}


def audit():
    """Exact dimensionless controls. No measured current, mass or photon residue."""
    # Reference (m,p,E)=(4,3,5), variation (1,-2,-2/5).
    base, variation = (Q(4, 5), 0, Q(3, 5)), (Q(33, 125), 0, Q(-44, 125))
    mode = lowest(4, 3, base, 1, -2, variation)
    check(mode["source_per_curl_amplitude"] == Q(-3, 20)
          and mode["d_source_per_curl_amplitude"] == Q(-3, 250), "moving curl normalization")
    # For (+X,+/-Y) controls use the same spin axis and m_rate=1.
    slopes = []
    for sign in (1, -1):
        state = (Q(3, 5), sign*Q(4, 5), 0)
        motion = (-6*state[1], 6*state[0], 8*state[1])
        data = current(4, 3, state, 1, -2, motion)
        j, dj, ddj = (data[k] for k in ("longitudinal", "current_slope", "d_current_slope"))
        check(dj == data["d_longitudinal"] and recover(4, 3, 1, j, dj, ddj) == state,
              "current reconstruction")
        slopes.append([str(v) for v in (j, dj, ddj)])
    # Explicit spinor contractions. Charge sign retained in both amplitudes.
    minimal = breit(4, 3, 5, 1, -2, "-4/5", "-3/5", "-33/125", "44/125")
    check(minimal == {"F1": 1, "F2": 0, "d_F1": 0, "d_F2": 0}, "minimal tree")
    # Same two-point function and Ward contraction with an extra Pauli derivative.
    extra = breit(4, 3, 5, 1, -2, "-4/5", "-3/5", Q(-33, 125)+Q(3, 20), Q(44, 125)-Q(1, 5))
    check(extra["d_F1"] == 0 and extra["d_F2"] == Q(1, 3), "transverse witness")
    return {
        "scope": "intrinsic unit-charge free polarized mode and separate tangent controls",
        "lowest_mode": _text(mode),
        "phase_pair_current_and_two_time_derivatives": slopes,
        "finite_Breit_minimal": _text(minimal), "finite_Breit_transverse_control": _text(extra),
        "physical_photon_residue": None, "physical_F2_zero_transfer": None,
        "physical_prediction": False,
    }
