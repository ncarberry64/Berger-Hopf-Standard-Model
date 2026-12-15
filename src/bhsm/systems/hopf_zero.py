"""Round three-dimensional magnetic Dirac threshold in BHSM conventions.

A=t omega^3 already includes the electric coupling. The block calculation
is independent of the global magnetic inequality. The latter is imported
explicitly as a preprint-level mathematical input in docs/hopf_zero.md.
"""
from fractions import Fraction as Q

import mpmath as mp

from .phase_bounds import check, val


def edges(n, t):
    """Unpaired weights of R D_t in the isotypical block j=n/2."""
    check(type(n) is int and n >= 0, "nonnegative angular label")
    base = Q(2*n+3, 2)
    return base+val(t), base-val(t)


def mixed(n, k, t):
    """Half trace and squared half splitting on |k,up>, |k+1,down>."""
    check(type(n) is int and type(k) is int and 0 <= k < n, "paired weights required")
    split = (2*k-n+1+val(t))**2+4*(n-k)*(k+1)
    check(split >= 4*n, "mixed spectral bound")
    return Q(1, 2), split


def kernel(t):
    """Full dimension at a given signed amplitude, without a spectral cutoff."""
    level = abs(val(t))-Q(3, 2)
    return int(level)+1 if level >= 0 and level.denominator == 1 else 0


def crossing(n):
    t = edges(n, 0)[0]
    check(kernel(t) == kernel(-t) == n+1, "multiplicity")
    return {
        "level": n, "abs_connection": str(t), "spatial_kernel_dimension": n+1,
        "B_norm_times_R_squared": str(2*t),
        "energy_times_R_over_Z_pi_squared": str(4*t*t),
        "abelian_helicity_over_4pi_squared": str(t*t),
    }


def flat_profile(r, length):
    """Pullback of the first mode into ordinary Euclidean three-space."""
    check(r >= 0 and length > 0, "positive length and nonnegative radius")
    omega = 2*length/(length**2+r**2)
    return {
        "omega": omega, "magnetic_norm": 3*omega**2,
        "unit_spinor_density": omega**2/(4*mp.pi**2*length),
        "energy_density_over_Z": 9*omega**4/2,
        "parallel_curl_over_B": 2*omega,
    }


def local_response(mR, coefficient, pairs=1):
    """Ground positive leg with complementary subtraction, scalar held fixed.

    t is the common connection. The static field costs 4 pi² Z t² / R.
    This compares local Maxwell stiffness with the exact threshold only.
    """
    check(mR > 0 and coefficient > 0 and type(pairs) is int and pairs > 0,
          "positive mass, stiffness and pair count")
    p = mp.mpf("1.5")
    stiffness = 8*mp.pi**2*coefficient
    def force(t):
        return stiffness*t+2*pairs*(p+t)/mp.sqrt(mR**2+(p+t)**2)
    lo, hi = -p, mp.mpf(0)
    for _ in range(mp.mp.prec+32):
        mid = (lo+hi)/2
        if mid == lo or mid == hi:
            break
        if force(mid) < 0:
            lo = mid
        else:
            hi = mid
    t = (lo+hi)/2
    check(-p < t < 0 and abs(force(t)) < mp.mpf("1e5")*mp.eps, "response root")
    return {"t": t, "momentum_times_radius": p+t,
            "required_current_at_threshold": stiffness*p, "actual_current_at_threshold": 0,
            "threshold_fraction": abs(t)/p,
            "stationary_pair_current": stiffness*t}


def audit(p):
    with mp.workdps(46):
        rows = [crossing(n) for n in range(6)]
        check(kernel(-1) == 0 and kernel(0) == 0 and kernel(Q(7, 2)) == 3
              and kernel(Q(9, 2)) == 4, "Hopf versus family count")
        mass = p.masses[2]*p.radius
        response = local_response(mass, sum(p.kinetic))
        check(response["threshold_fraction"] < mp.mpf("0.002"), "local comparison scale")
        trials = []
        for family, m in zip(("tau", "mu", "e"), p.masses, strict=True):
            q = m*p.radius
            t = (response if family == "e" else local_response(q, sum(p.kinetic)))["t"]
            cost = 2*mp.hypot(q, mp.mpf("1.5")+t)+4*mp.pi**2*sum(p.kinetic)*t*t
            check(cost < 9*mp.pi**2*sum(p.kinetic), "exterior branch excluded")
            trials.append({"family": family, "minimizing_t": mp.nstr(t, 17),
                           "pair_plus_field_times_radius": mp.nstr(cost, 17),
                           "pair_at_spatial_zero_times_radius": mp.nstr(2*q, 17)})
        check(all(mp.mpf(trials[j]["pair_plus_field_times_radius"]) >
                  mp.mpf(trials[j+1]["pair_plus_field_times_radius"]) for j in (0, 1)),
              "positive mass ordering")
        return {
            "common_field_rank": trials, "minimum_given_retained_masses": "e",
            "scope": "round spatial Weyl operator with a prescribed magnetic connection",
            "body": "A=t omega3, charge absorbed, curl(omega3)=2 omega3/R",
            "first_crossings": rows, "all_crossings": "|t|=n+3/2 with dimension n+1 for n>=0",
            "unit_Hopf_connection_kernel": kernel(1),
            "external_global_bound": {
                "source": "https://arxiv.org/abs/2607.23827v3",
                "input": "Wang and Zhang, Theorem 1.6, preprint, assumed for smooth round data",
                "magnetic_energy_times_R_over_Z_pi_squared_lower_bound": "9",
                "attained_by": "abs(t)=3/2, zero electric field",
                "spatial_zero_mode_required": True,
                "applies_to_unconstrained_Maxwell": False,
            },
            "flat_pullback": {"unit_norm": "1", "energy_times_length_over_Z_pi_squared": "9",
                              "field_gradient_peak_over_length": "1/sqrt(5)",
                              "energy_gradient_peak_over_length": "1/3",
                              "finite_stationary_size_from_magnetic_energy_alone": False},
            "local_static": {k: mp.nstr(v, 18) for k, v in {
                **response, "mR": mass, "kinetic_control_Z": sum(p.kinetic)}.items()},
            "charge_and_spin_derived_from_Maxwell": False,
            "electron_identified": False, "three_family_cutoff": False,
        }
