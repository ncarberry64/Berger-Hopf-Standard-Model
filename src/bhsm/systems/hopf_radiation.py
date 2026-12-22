"""Exact two-curl Maxwell transfer on a prescribed closed round geometry.

All energies and integrated powers below are divided by pi^2. The initial
two magnetic coefficients are one in structural Maxwell units. This extra
negative-curl comparison mode has no assigned BHSM production coefficient.
"""
from .phase_bounds import check, val


def local(D, cosine, sine, R=1):
    """D=cos(2r) labels position. Supply cos(4 eta), sin(4 eta) in conformal time.

    The radial flux is its signed coefficient times sqrt(1-D^2). Components
    refer to comoving orthonormal observers, ordered radial, alpha, beta.
    """
    D, c, s, R = map(val, (D, cosine, sine, R))
    check(-1 <= D <= 1 and R > 0, "round location and positive scale required")
    check(c*c+s*s == 1, "inconsistent conformal phase")
    electric = (1-D)*(1-c)/(2*R**4)
    magnetic = (1+D)*(1+c)/(2*R**4)
    rho = magnetic+electric
    coeff = s/R**4
    gap = rho*rho-coeff*coeff*(1-D*D)
    check(gap == (D+c)**2/R**8, "Maxwell causal invariant")
    return {
        "electric_energy_density": electric, "magnetic_energy_density": magnetic,
        "density": rho, "radial_flux_coefficient": coeff,
        "radial_pressure": rho, "alpha_pressure": rho-2*magnetic,
        "beta_pressure": rho-2*electric, "density_squared_minus_flux_squared": gap,
    }


def tube(d, cosine, sine, *, R=1, hubble=0, cut_rate=0):
    """Inventory of D>d. hubble is d(log R)/dt. cut_rate is dd/d eta.

    Poynting power, boundary sweep and expansion work are positive for a
    loss from this region. The moving cut has no assigned material stress.
    """
    d, c, s, R, H, dd = map(val, (d, cosine, sine, R, hubble, cut_rate))
    check(-1 < d < 1, "regular torus required")
    check(dd*dd < 4*(1-d*d), "timelike cut required")
    wall = local(d, c, s, R)
    width, moment = 1-d, (1-d*d)/2
    magnetic = (1+c)*(width+moment)/(2*R)
    electric = (1-c)*(width-moment)/(2*R)
    energy = magnetic+electric
    # Area / pi^2 = 2 R^2 sqrt(1-d^2), v = -dd/(2 sqrt(1-d^2)).
    outward = 2*R**2*(1-d*d)*wall["radial_flux_coefficient"]
    sweep = R**2*dd*wall["density"]
    work = H*energy
    # Direct proper-time derivative of the storage integral.
    rate = (-(1+d*c)*dd-4*s*moment)/R**2-H*(width+c*moment)/R
    check(rate+outward+sweep+work == 0, "moving-region work identity")
    return {
        "magnetic": magnetic, "electric": electric, "energy": energy,
        "proper_energy_rate": rate, "poynting_out": outward,
        "sweep_loss": sweep, "net_crossing_out": outward+sweep,
        "expansion_loss": work,
    }


def integrated(d, initial_cosine, final_cosine):
    """Signed flux integral for a fixed cut, weighted by R, divided by pi^2."""
    d, start, end = map(val, (d, initial_cosine, final_cosine))
    check(-1 < d < 1 and abs(start) <= 1 and abs(end) <= 1, "cut or phase out of range")
    return (1-d*d)*(start-end)/2


def audit():
    """Exact controls. No field response or geometric scale is fitted."""
    start = tube(0, 1, 0)
    peak = tube(0, 0, 1)
    end = tube(0, -1, 0)
    sent = integrated(0, 1, -1)
    moving = tube("3/5", "-7/25", "24/25", R=2, hubble="1/6", cut_rate="-16/25")
    check(start["energy"]-end["energy"] == sent == 1 and peak["poynting_out"] == 2,
          "half-volume transit")
    check(integrated(0, -1, 1) == -sent and moving["sweep_loss"] != 0, "return and sweep")
    # The integral of flux already accounts for the lost storage.
    doubled = start["energy"]-end["energy"]-2*sent
    check(doubled != 0, "lost duplicate energy check")
    return {
        "scope": "conditional source-free Maxwell comparison on a prescribed closed round metric",
        "assumptions": ["initial unit magnetic amplitudes in opposite curl sectors",
                        "zero initial electric field", "oriented D>d cut, conformal time eta"],
        "normalization": "energies and powers divided by pi^2, c=1",
        "half_volume_R_one": {
            "eta_0": {k: str(v) for k, v in start.items()},
            "eta_pi_over_8": {k: str(v) for k, v in peak.items()},
            "eta_pi_over_4": {k: str(v) for k, v in end.items()},
            "net_transfer_0_to_pi_over_4": str(sent),
            "net_transfer_0_to_pi_over_2": str(integrated(0, 1, 1)),
            "residual_if_flux_counted_twice": str(doubled),
        },
        "moving_input": {"d": "3/5", "cos_4eta": "-7/25", "sin_4eta": "24/25",
                         "R": "2", "H": "1/6", "d_prime": "-16/25"},
        "moving_cut": {k: str(v) for k, v in moving.items()},
        "negative_curl_in_saved_triplet": False,
        "physical_amplitude": None, "metric_backreaction_solved": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
