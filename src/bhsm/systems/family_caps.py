"""One neutralized family at a time on the same frozen reciprocal caps.

Read the electron equilibrium, static transfer and electron oscillator from
the existing studies. Only mu and tau require new stationary solves.
"""
from fractions import Fraction as Q
from functools import cache
from math import comb

import mpmath as mp

from .phase_bounds import check


def separation():
    """Rational margins for the two field directions in docs/family_caps.md."""
    lo, hi = Q("3.14159265358979"), Q("3.14159265358980")
    # N = integral Lambda^3 cos(x), L = integral Lambda cos(x)^5.
    def norm(a, b):
        return 1048576*(17552925952-1758511755*a*a)/(573597399375*b**6)

    nlo, nhi = norm(hi, hi), norm(lo, lo)
    low = 692224/(165375*hi**2)
    zlo = 512*(43264-3675*hi**2)/(11025*hi**5)
    zhi = 512*(43264-3675*lo**2)/(11025*lo**5)
    check(Q("1.06125") < zlo < zhi < Q("1.06126"), "parent ratio")
    check(nlo*(15/(2*hi*zhi))**2 > Q("1.89")
          and nhi*(15/(2*lo*zlo))**2 < Q("1.90"), "source norm")
    loss = 1-low**3/(nhi*(5*hi/32)*(35*hi/256))
    check(loss < Q(".035"), "projection angle")
    check(8/(3*hi) > Q(".848") and 4/(5*lo) < Q(".255")
          and 16/lo**2-Q("1.5") < Q(".122")
          and 16/hi**2*Q(".348") > (Q(".255")/Q(".848"))**2, "potential bound")
    gap = Q("20.878")-Q("20.26")
    cost = (16+256*Q(".035")/(gap-16*Q(".035")))/Q("1.89")
    check(gap > 16*Q(".035") and cost < 100, "orthogonal form bound")
    deriv = Q("1.90")/Q("3.5")*(1/Q("3.5")+1/gap)
    check(deriv < Q("1.04") and 2*hi < Q("6.3"), "propagating gain")
    # L = r times the momentum coefficient in the latitude equation.
    check(Q("1.90")/Q("4.878") < Q(".39")
          and 3-3*Q(".39")/(16*lo**2*Q(".994")) > Q("2.992")
          and 3-3*Q(".70")/(16*hi**3*Q(".996"))+Q(".000002") < Q("2.9958"),
          "momentum range")
    check(zlo**2*(Q("2.99999999")**2+Q("2.992")**2)-Q(".000004") > Q("20.21")
          and zhi**2*(Q("3.00000001")**2+Q("2.9958")**2) < Q("20.245")
          and zlo**2*Q("2.992")**2-Q(".000004") > 10
          and zhi**2*(Q(".184")**2+Q("3.000002")**2) < Q("10.18"), "bare windows")
    # Upper bounds for the Schur derivative using both fields and the scalar.
    hp = deriv/39**2
    tiny = Q(".005")/9000
    slope = Q("2.5")*(Q(".020")*deriv+hp*(Q(".04")+Q(".001")*tiny)**2+tiny**2)
    check(slope < Q(".06") and Q("2.5")*(Q(".004")**2+Q("1.9")*Q(".022")) < Q(".11")
          and -Q(".018")/100+Q(".002")/3900+Q(".005")**2/9000 < 0, "root signature")
    return {
        "free_second_floor": "20.878", "zero_projection_floor": "20.26",
        "projection_sine_squared_ceiling": "0.035", "root_slope_ceiling": "0.06",
        "negative_energy_oscillators_per_separate_run": 1,
        "mu_squared_frequency_window": ["9.8", "10.3"],
        "tau_squared_frequency_window": ["20.18", "20.26"],
    }


def matrices(n, zeta):
    """Moments for the archived powers cos(x)^1 through cos(x)^n, no grid."""
    @cache
    def integral(a, b):
        # Integral x^a cos(x)^b over the quadrant, by parts.
        if b == 0:
            return (mp.pi/2)**(a+1)/(a+1)
        boundary = ((mp.pi/2)**a-int(a == 1) if b == 1
                    else (b-1)*integral(a, b-2)/b)
        return boundary if a < 2 else boundary-a*(a-1)*integral(a-2, b)/(b*b)

    def power(j, n):
        # Integral F^j cos(x)^n, F=2(x+sin(x)cos(x))/pi.
        total = mp.mpf(0)
        for i in range(j+1):
            for k in range(i//2+1):
                a, b = j-i, n+i+2*k
                term = (integral(a, b) if i % 2 == 0 else
                        (a*integral(a-1, b+1) if a else mp.mpf(1))/(b+1))
                total += (-1)**k*comb(j, i)*comb(i//2, k)*term
        return total*(2/mp.pi)**j

    lam = [power(0, j)-power(2, j) for j in range(2*n+2)]
    f = mp.matrix([15*(2*lam[j]-power(0, j)+power(4, j))/(2*mp.pi*zeta)
                   for j in range(2, n+2)])
    K, M = mp.zeros(n), mp.zeros(n)
    for i in range(n):
        for j in range(n):
            h = (i+1)*(j+1)
            M[i, j] = lam[i+j+3]
            K[i, j] = (4+h)*lam[i+j+1]-h*M[i, j]
    return K, M, f


def _show(**kwargs):
    return {key: mp.nstr(value, 15) for key, value in kwargs.items()}


def stationary(name, m, r, v0, static, factor):
    """Solve the field readings exactly at each trial scalar and Bloch latitude."""
    W, k = 2*mp.pi**2*r**3*v0**2, v0**2/8
    gain = static["gain"]

    def fields(a, z):
        common = -3*gain*z/(32*mp.pi**2*r)
        delta = gain*z/(r*(20*mp.pi**2+gain*W*a*a/r**2))
        return common+5*delta/8, common-3*delta/8

    def equations(a, z):
        x = mp.sqrt(1-z*z)
        w, b = fields(a, z)
        return (x*((3+(w+3*b)/2)/r+z/(W*a*a))-2*m*a*z,
                W*k*a*(a*a-1)+2*m*x+W*a*(w-b)**2/(4*r*r)-z*z/(W*a**3))

    a, z = mp.findroot(equations, (1, 1/mp.sqrt(1+(2*m*r/3)**2)))
    x = mp.sqrt(1-z*z)
    w, b = fields(a, z)
    force = W*a*a*(w-b)/(4*r*r)
    d = (z/(2*r)+force, 3*z/(2*r)-force)
    scales = (8*mp.pi**2, 40*mp.pi**2/3)
    gamma = sum(j*j/c for j, c in zip(d, scales, strict=True))
    residual = max(*map(abs, equations(a, z)),
                   *(abs(u+gain*j/c) for u, j, c in zip((w, b), d, scales, strict=True)))
    shift = (3+(w+3*b)/2)/r
    trace = shift*z+3*(z*z/(2*W*a*a)-W*k*(a*a-1)**2/4)-force*(w-b)/2
    moment = factor*trace+gamma*(static["material_per_gamma"]+static["field_per_gamma"])
    check(-mp.mpf("1e-9") < a-1 < 0 and residual < mp.mpf("1e-36")
          and 0 < w-b < z*r/(W*a*a) and trace > 2 and moment > 0, "stationary equations")
    check((name == "tau" and .70 < z < .72) or (name == "mu" and .99 < z < 1),
          "family branch")
    row = _show(scalar_shift=a-1, x=x, z=z, electric_current=-2*z,
                projected_weak=w, projected_hypercharge=b, rotation_rate=-z/(W*a*a),
                pressure_trace=trace, required_other_moment=-moment)
    return row, (a, x, z, w-b)


def dynamics(m, r, R, v0, state, static_gain, gain):
    """Constrained pencil in parent conformal time with either gauge response."""
    a, x, z, delta = state
    W = 2*mp.pi**2*r**3*v0**2
    spin2 = R**2*2*m*a*x
    bare = spin2*(2*m*a/x**3-1/(W*a*a))
    scalar = R**2*(v0**2*(3*a*a-1)/8+3*z*z/(W**2*a**4)+delta**2/(4*r*r))
    cross = -R*(2*m*z/x+2*z/(W*a**3))/mp.sqrt(W)
    mixing = R*mp.sqrt(W)*a*delta/(2*mp.sqrt(5)*mp.pi*r*r)
    lift = W*a*a/(20*mp.pi**2*r*r)
    parallel, perp2 = -1/(4*mp.sqrt(5)*mp.pi*r), 3/(16*mp.pi**2*r*r)
    check(0 < spin2 < 2.5 and scalar > 10000 and abs(cross) < .004
          and abs(mixing) < .001 and .018 < perp2 < .020 and abs(parallel) < .04
          and lift > 4000, "tangent outside continuum comparison")

    def root(response):
        def residual(lam):
            g = response(lam)
            h = g/(1+lift*g)
            d = cross-mixing*h*parallel
            return lam-bare-spin2*(perp2*g+parallel**2*h+d*d/(scalar-lam-mixing**2*h))

        lam = mp.findroot(residual, (bare, bare+mp.mpf(".0001")), tol=mp.mpf("1e-38"))
        check(abs(residual(lam)) < mp.mpf("1e-33"), "oscillator root")
        return _show(shift=lam-bare, radial_gain=response(lam),
                     squared_conformal_frequency=lam, proper_frequency=mp.sqrt(lam)/R)

    adiabatic = root(lambda _: static_gain)
    dynamic = root(gain)
    check(mp.mpf(dynamic["shift"]) < 0 < mp.mpf(adiabatic["shift"]), "dynamic sign")
    return {**_show(bare_squared_conformal_frequency=bare),
            "instantaneous_gauge": adiabatic, "propagating_gauge": dynamic}


def audit(electron, bubble, coupled):
    """Three separate relative equilibria. No simultaneous family occupations."""
    saved = electron["results"]["electron"]
    internal = bubble["results"]["internal"]
    local = coupled["results"]["local"]
    launch = local["branches"]["empty"]["initial"]
    slots = electron["results"]["families"]["slots"]
    ref = saved["radial_comparison"][-1]
    check(saved["fixed_material_and_round_geometry"] and saved["kinetic_control_KF5"] == 1
          and not saved["bounded_incremental_pole_stress"] and internal["bounded_reduced_linear_evolution"]
          and not internal["shape_dynamics_included"] and launch["A"] == launch["C"]
          and ref["dimension"] == internal["radial_dimension_per_field"] == 16
          and [row["family"] for row in slots] == ["tau", "mu", "e"], "cap archive")
    bounds = separation()
    with mp.workdps(58):
        r, v0 = mp.mpf(launch["A"]), mp.mpf(local["v0"])
        ratio = 512*(43264-3675*mp.pi**2)/(11025*mp.pi**5)
        static = {key: mp.mpf(ref[key]) for key in
                  ("gain", "material_per_gamma", "field_per_gamma")}
        factor = mp.mpf(saved["moment_per_trace"])
        masses = [v0*mp.mpf(slot["kernel_Y_12_significant_digits"])/mp.sqrt(2)
                  for slot in slots]
        check(abs(ratio-mp.mpf(saved["zeta"])) < mp.mpf("1e-16")
              and .994 < r < .996 and 210 < v0 < 212 and factor > 0
              and min(static.values()) > 0 and abs(2*r*masses[0]-3) < mp.mpf("1e-15")
              and .060 < masses[1]/masses[0] < .061
              and .00029 < masses[2]/masses[0] < .00030, "shared controls")
        K, M, f = matrices(ref["dimension"], ratio)

        def gain(lam):
            return mp.fdot(f, mp.lu_solve(K-lam*M, f))

        check(abs(gain(0)-static["gain"]) < mp.mpf("1e-16")
              and abs(static["gain"]-mp.mpf(internal["instantaneous_gauge"]["radial_gain"]))
              < mp.mpf("1e-14"), "archived radial gain")
        old = saved["static_relative_equilibrium"]
        check(mp.mpf(old["scalar_shift"]) > 0 and mp.mpf(old["required_other_moment"]) < 0
              and mp.mpf(internal["propagating_gauge"]["shift"]) < 0
              < mp.mpf(internal["instantaneous_gauge"]["shift"]), "electron comparison")
        rows = {"e": {"source": "archived",
                      "stationary": {key.removeprefix("electron_"): old[key] for key in (
                          "electron_x", "electron_z", "scalar_shift", "electric_current",
                          "projected_weak", "projected_hypercharge", "rotation_rate",
                          "pressure_trace", "required_other_moment")},
                      **{key: internal[key] for key in ("bare_squared_conformal_frequency",
                                                       "instantaneous_gauge", "propagating_gauge")}}}
        for name, mass in zip(("tau", "mu"), masses[:2], strict=True):
            row, state = stationary(name, mass, r, v0, static, factor)
            result = dynamics(mass, r, ratio*r, v0, state, static["gain"], gain)
            low, high = map(mp.mpf, bounds[name+"_squared_frequency_window"])
            check(low < mp.mpf(result["propagating_gauge"]["squared_conformal_frequency"])
                  < mp.mpf(result["bare_squared_conformal_frequency"]) < high, "root window")
            rows[name] = {"source": "new", "stationary": row, **result}
        return {
            "scope": "fixed round caps and material, one charged occupation and its deficit per run",
            "shared_static_gain": ref["gain"], "radial_dimension_per_field": ref["dimension"],
            "separate_families": rows, "continuum_bounds": bounds,
            "bounded_reduced_linear_evolution": True, "constrained_energy_minimum": False,
            "simultaneous_occupations_included": False,
            "pole_obstruction_removed": False, "smooth_cartesian_tip": False,
            "shape_dynamics_included": False, "nonlinear_stability_established": False,
            "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        }
