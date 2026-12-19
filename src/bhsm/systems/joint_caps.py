"""Simultaneous three-slot stationary response on the fixed reciprocal caps."""
from fractions import Fraction as Q

import mpmath as mp

from .family_caps import matrices
from .phase_bounds import check


def margins():
    """Rational checks for the stationary box and three continuum roots."""
    r0, r1, z0, z1 = map(Q, (".9949", ".995", "1.06125", "1.06126"))
    lo, hi = Q("3.14159"), Q("3.14160")
    # Static susceptibility between 1/pi and .39. Bound J including the lift.
    j = 3*Q(".39")/(16*lo**2*r0**2)
    check(j < Q(".0076") and 3/(16*hi**3*r1**2)-Q(".000002") > Q(".006"),
          "feedback sign")
    check(3/r1-3*j > Q("2.99") and 3/r0-Q(".006")*Q("2.68") < 3,
          "stationary common momentum")
    # The trial endpoints for B, not solved slot values.
    check(Q("2.99")**2 > Q(".70")**2*(Q("2.99")**2+Q("3.016")**2)
          and Q("2.99")**2 > Q(".99")**2*(Q("2.99")**2+Q(".182")**2),
          "sum of latitudes")
    check((z0*r0*Q("2.99"))**2 > Q("9.96")
          and (z1*r1)**2*(9+Q("3.016")**2) < Q("20.19"), "diagonal window")
    check((z1*r1)**2*(Q("3.016")**2/Q("4.24")+2*Q(".182")**2/Q("2.99"))
          < Q("2.5") and Q("3.015")**2+Q("2.99")**2 > Q("4.24")**2,
          "collective source norm")
    check(Q("2.5")*(Q(".020")*Q("1.9")/Q("3.5")+Q(".000002")) < Q(".028"),
          "downward displacement")
    check(Q(".06") < 1 and 3*Q(".06") < 1, "three-dimensional graph")
    return {"collective_diagonal_floor": "9.96", "collective_diagonal_ceiling": "20.19",
            "shift_magnitude_below": "0.028", "graph_correction_squared_below": "0.06"}


def equilibrium(r, v, masses, chi):
    """One scalar, one total neutral angular momentum and two common fields."""
    W, k = 2*mp.pi**2*r**3*v**2, v**2/8

    def state(a, B):
        h = [2*m*a for m in masses]
        energy = [mp.sqrt(B**2+t**2) for t in h]
        x = [t/u for t, u in zip(h, energy)]
        z = [B/u for u in energy]
        S = sum(z)
        delta = chi*S/(r*(20*mp.pi**2+chi*W*a*a/r**2))
        common = -3*chi*S/(32*mp.pi**2*r)
        return energy, x, z, common+5*delta/8, common-3*delta/8

    def equations(a, B):
        _, x, z, w, b = state(a, B)
        S = sum(z)
        return (W*k*a*(a*a-1)+2*mp.fdot(masses, x)-S**2/(W*a**3)
                +W*a*(w-b)**2/(4*r*r),
                B-(3+(w+3*b)/2)/r-S/(W*a*a))

    a, B = mp.findroot(equations, (1, mp.mpf("2.996")))
    data = state(a, B)
    _, _, z, w, b = data
    error = max(map(abs, equations(a, B)))
    check(error < mp.mpf("1e-36") and 1-mp.mpf("1e-9") < a < 1 and 2.99 < B < 3
          and 2.68 < sum(z) < 3 and 0 < w-b < r*sum(z)/(W*a*a), "joint equilibrium")
    return (a, B, *data)


def oscillator(r, R, v, state, gain):
    """Rank-one Schur complement. Order the modes from lightest to heaviest."""
    a, B, energies, x, z, w, b = state
    S, delta, W = sum(z), w-b, 2*mp.pi**2*r**3*v**2
    D = [(R*u)**2 for u in reversed(energies)]
    vv = [R**2*t*t*u for t, u in reversed(list(zip(x, energies)))]
    scalar = R**2*(v**2*(3*a*a-1)/8+3*S*S/(W*W*a**4)+delta**2/(4*r*r))
    cross = -R*(B/a+2*S/(W*a**3))/mp.sqrt(W)
    mix = R*mp.sqrt(W)*a*delta/(2*mp.sqrt(5)*mp.pi*r*r)
    lift = W*a*a/(20*mp.pi**2*r*r)
    d1, d22 = -1/(4*mp.sqrt(5)*mp.pi*r), 3/(16*mp.pi**2*r*r)
    check(9.96 < D[0] < D[1] < D[2] < 20.19 and sum(vv) < 2.5
          and scalar > 10000 and abs(cross) < .004 and abs(mix) < .001
          and lift > 4000 and .018 < d22 < .020 and abs(d1) < .04, "pencil bounds")

    def coefficient(lam):
        g = gain(lam)
        h = g/(1+lift*g)
        return (d22*g+d1**2*h+(cross-mix*d1*h)**2/(scalar-lam-mix*mix*h)
                -1/(W*a*a))

    rows = []
    for i, d in enumerate(D):
        # Avoid the nearly singular resolvent at the light mode by clearing its pole.
        def secular(lam):
            other = sum(q/(lam-p) for j, (q, p) in enumerate(zip(vv, D)) if j != i)
            return lam-d-coefficient(lam)*(vv[i]+(lam-d)*other)
        lam = mp.findroot(secular, (d, d+mp.mpf("1e-6")), tol=mp.mpf("1e-35"))
        u = mp.matrix([mp.sqrt(q)/(lam-p) for q, p in zip(vv, D)])
        u /= mp.norm(u)
        vcol = mp.matrix(list(map(mp.sqrt, vv)))
        residual = mp.norm((mp.diag(D)+coefficient(lam)*vcol*vcol.T)*u-lam*u)
        check((D[i-1] if i else mp.mpf("9.8")) < lam < d and d-lam < .028
              and residual < mp.mpf("1e-24"), "collective root")
        rows.append({"diagonal": mp.nstr(d, 15), "squared_frequency": mp.nstr(lam, 15),
                     "shift": mp.nstr(lam-d, 12),
                     "matter_weights_e_mu_tau": [mp.nstr(val**2, 12) for val in u]})
    return rows


def audit(electron, coupled, separate):
    """Replay new collective variables from the previously fixed controls."""
    saved = electron["results"]["electron"]
    static = saved["radial_comparison"][-1]
    local = coupled["results"]["local"]
    check(separate["continuum_bounds"]["zero_projection_floor"] == "20.26"
          and separate["shared_static_gain"] == static["gain"], "shared gain")
    with mp.workdps(56):
        r = mp.mpf(local["branches"]["empty"]["initial"]["A"])
        v = mp.mpf(local["v0"])
        masses = [v*mp.mpf(row["kernel_Y_12_significant_digits"])/mp.sqrt(2)
                  for row in electron["results"]["families"]["slots"]]
        ratio = 512*(43264-3675*mp.pi**2)/(11025*mp.pi**5)
        chi = mp.mpf(static["gain"])
        W = 2*mp.pi**2*r**3*v**2
        result = equilibrium(r, v, masses, chi)
        a, B, _, x, z, w, b = result
        S = sum(z)
        K, M, f = matrices(static["dimension"], ratio)

        def gain(lam):
            return mp.fdot(f, mp.lu_solve(K-lam*M, f))

        modes = oscillator(r, ratio*r, v, result, gain)
        # Compute pressure and the field cost just once, using the total source.
        U = W*v**2*(a*a-1)**2/32
        ang = S*S/(2*W*a*a)
        lift = W*a*a*(w-b)**2/(8*r*r)
        force = W*a*a*(w-b)/(4*r*r)
        loads = (S/(2*r)+force, 3*S/(2*r)-force)
        C = (8*mp.pi**2, 40*mp.pi**2/3)
        gamma = sum(value**2/c for value, c in zip(loads, C))
        check(max(abs(t+chi*p/c) for t, p, c in zip((w, b), loads, C)) < mp.mpf("1e-40"),
              "both current returns")
        kinetic = S*(3+(w+3*b)/2)/r
        total = 2*a*mp.fdot(masses, x)+kinetic+ang+U+lift+chi*gamma/2
        trace = kinetic+3*(ang-U)-lift
        missing = -(trace*mp.mpf(saved["moment_per_trace"])
                    +gamma*sum(mp.mpf(static[key]) for key in ("material_per_gamma", "field_per_gamma")))
        singles = separate["separate_families"]
        j_sum = sum(mp.mpf(row["stationary"]["electric_current"]) for row in singles.values())
        check(total > 0 and missing < 0 and abs(-2*S-j_sum) > mp.mpf("1e-6"),
              "shared response must be solved jointly")
        values = {"scalar_shift": a-1, "common_momentum_coefficient": B,
                  "scalar_angular_momentum": -S, "electric_current": -2*S,
                  "current_minus_sum_of_separate_runs": -2*S-j_sum, "projected_weak": w,
                  "projected_hypercharge": b, "total_energy": total,
                  "pressure_trace": trace, "required_other_moment": missing}
        return {
            "status": "conditional fixed material and geometry, three compensated pairs",
            "static": {k: mp.nstr(val, 15) for k, val in values.items()},
            "x_tau_mu_e": [mp.nstr(t, 15) for t in x], "z_tau_mu_e": [mp.nstr(t, 15) for t in z],
            "mode_order": ["e", "mu", "tau"], "radial_dimension_per_field": static["dimension"],
            "collective_modes": modes, "continuum_bounds": margins(),
            "bounded_constrained_linear_evolution": True, "negative_energy_modes": 3,
            "nonzero_energy_with_smooth_tips_and_zero_missing_moment_on_stationary_branch": False,
            "shape_stability": None, "physical_poles": None, "nonlinear_stability": None,
            "empirical_reference": None, "relative_error": None, "physical_prediction": False,
        }
