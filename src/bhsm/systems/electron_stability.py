"""Constrained oscillations of the previously saved one-electron comparison.

The material labels, spatial metric and radius stay fixed. The Bloch vector,
neutral scalar and the two radial gauge fields can move. The energy saddle
has one isolated, negative-energy oscillator in this reduced sector.
"""
from dataclasses import dataclass
from fractions import Fraction as Q

import mpmath as mp

from . import electron_equilibrium as eq
from .phase_bounds import check


@dataclass(frozen=True)
class Tangent:
    radius: object
    bare: object
    scalar: object
    spin: object
    cross: object
    coupling: object
    lift: object
    parallel: object
    perp2: object


def tangent(p, saved):
    """Mass-normalized pencil using time t/R, with R the parent radius."""
    data = saved["static_relative_equilibrium"]
    r, m = p.radius, p.masses[2]
    a = 1+mp.mpf(data["scalar_shift"])
    x, z, w, b = (mp.mpf(data[key]) for key in
                  ("electron_x", "electron_z", "projected_weak", "projected_hypercharge"))
    W = 2*mp.pi**2*r**3*p.v0**2
    k = p.v0**2/8
    ratio = 512*(43264-3675*mp.pi**2)/(11025*mp.pi**5)
    R = ratio*r
    check(abs(ratio-mp.mpf(saved["zeta"])) < mp.mpf("1e-16")
          and saved["kinetic_control_KF5"] == 1 and saved["fixed_material_and_round_geometry"],
          "unexpected material control")
    check(mp.mpf(".99") < r < 1 and 0 < m < mp.mpf(".00046") and W > 800000 and k > 5500
          and abs(a-1) < mp.mpf("1e-10") and 0 < x < mp.mpf(".001")
          and mp.mpf(".999999") < z <= 1 and -mp.mpf(".008") < b < w < 0
          and w-b < z*r/(W*a*a), "outside positive branch")
    A = 2*m*a*x
    bare = R**2*A*(2*m*a/x**3-1/(W*a*a))
    scalar = R**2*(k*(3*a*a-1)+3*z*z/(W*W*a**4)+(w-b)**2/(4*r*r))
    spin = R*mp.sqrt(A)
    cross = R*(-2*m*z/x-2*z/(W*a**3))/mp.sqrt(W)
    coupling = R*mp.sqrt(W)*a*(w-b)/(2*r*r*mp.sqrt(5)*mp.pi)
    lift = W*a*a/(20*r*r*mp.pi**2)
    parallel = -1/(4*r*mp.sqrt(5)*mp.pi)
    perp2 = 3/(16*r*r*mp.pi**2)
    check(9.9 < bare < 10.2 and scalar > 10000 and spin**2 < mp.mpf("1.1e-6")
          and abs(cross) < mp.mpf(".004") and abs(coupling) < mp.mpf(".001")
          and lift > 4000 and parallel**2 < mp.mpf(".002") and perp2 > mp.mpf(".018"),
          "oscillator bounds")
    return Tangent(R, bare, scalar, spin, cross, coupling, lift, parallel, perp2)


def margins():
    """Check coarse rational bounds used in the continuum inequalities."""
    upper_pi = Q(22, 7)
    volume = 3*upper_pi/16
    loss = 1+Q(9, 8)*Q(13, 32)
    gap = 4+32/(upper_pi*loss)
    check(gap > Q("10.9") and 2*upper_pi < Q("6.3")
          and 9*volume*Q("6.9") < 2000, "cap separation")
    check(Q("6.3")*9*volume < 34 and 4000-34 > 3000, "dynamic gain")
    coupling2 = Q("1.1e-6")*(Q(".004")**2+Q(".021")*Q("2.4"))
    check(coupling2 < Q("1e-7") and coupling2/Q(".6")**2 < Q("1e-6"), "isolation")
    correction = -Q(".018")/34+Q(".002")/3000+Q(".005")**2/9000
    check(correction < 0, "frequency shift")
    return {"common_low_ceiling": "6.3", "remaining_floor": "10.9",
            "isolated_squared_frequency_window": ["9.8", "10.3"],
            "absolute_squared_frequency_shift_ceiling": "2e-7"}


def matrices(count, order=64):
    """Common angular forms for cos(x)**j, j=1,...,count."""
    _, rows = eq.grid(order)
    moments = [sum(dx*lam*c**j for dx, c, _, _, lam, *_ in rows)
               for j in range(2*count+2)]
    overlap = mp.matrix([sum(dx*beta*c**j for dx, c, *_, beta in rows)
                         for j in range(1, count+1)])
    K, M = mp.matrix(count), mp.matrix(count)
    for i in range(count):
        for j in range(count):
            product = (i+1)*(j+1)
            M[i, j] = moments[i+j+3]
            K[i, j] = (4+product)*moments[i+j+1]-product*M[i, j]
    return K, M, overlap


def correction(t, lam, gain):
    """Schur complement of both gauge directions and the scalar oscillator."""
    lifted = gain/(1+t.lift*gain)
    numerator = t.cross-t.coupling*lifted*t.parallel
    denominator = t.scalar-lam-t.coupling**2*lifted
    return t.spin**2*(gain*t.perp2+lifted*t.parallel**2+numerator**2/denominator)


def oscillation(t, response):
    lam = t.bare
    for _ in range(5):
        gain = response(lam)
        shift = correction(t, lam, gain)
        lam = t.bare+shift
    check(abs(shift-correction(t, lam, response(lam))) < mp.mpf("1e-29"), "pencil root")
    return {"radial_gain": gain, "shift": shift, "squared_conformal_frequency": lam,
            "proper_frequency": mp.sqrt(lam)/t.radius}


def audit(p, electron):
    saved = electron["results"]["electron"]
    ref = saved["radial_comparison"][-1]
    check(ref["dimension"] == 16 and not saved["constrained_energy_minimum"]
          and not saved["bounded_incremental_pole_stress"], "unexpected saved experiment")
    with mp.workdps(54):
        t = tangent(p, saved)
        K, M, overlap = matrices(ref["dimension"])

        def gain(lam):
            return mp.fdot(overlap, mp.lu_solve(K-lam*M, overlap))

        adiabatic = oscillation(t, lambda _: mp.mpf(ref["gain"]))
        dynamic = oscillation(t, gain)
        check(dynamic["shift"] < 0 < adiabatic["shift"], "response sign")

        def show(row):
            return {key: mp.nstr(value, 15) for key, value in row.items()}

        return {
            "scope": "linear fixed round caps, fixed material, one neutralized pair, weighted energy",
            "continuum_bounds": margins(), "negative_energy_modes": 1,
            "bounded_reduced_linear_evolution": True,
            "bare_squared_conformal_frequency": mp.nstr(t.bare, 15),
            "radial_dimension_per_field": ref["dimension"],
            "instantaneous_gauge": show(adiabatic), "propagating_gauge": show(dynamic),
            "constrained_energy_minimum": False, "shape_dynamics_included": False,
            "pole_obstruction_removed": False, "nonlinear_stability_established": False,
            "physical_prediction": False,
        }
