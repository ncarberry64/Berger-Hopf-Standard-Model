"""Forward induction from saved field scales and comparison with the split demand."""
import numpy as np
from scipy.optimize import brentq
from sympy import Poly, Rational as R, Symbol, sympify

from .gap_metric import require
from .seed_parent_modes import Parent
from .seed_split_cost import readouts
from .seed_velocity import Y, integral


def compact(x):
    return float(f"{x:.8g}") if abs(x) > 1e-17 else 0.


def start_check(p):
    z = np.zeros(p.n, complex)
    side = p.labels.index((-3, 1))
    z[[0, side]] = [1, 1j]
    u = p.source(z)
    shift = p.inv*u
    d = 2/135
    require(abs(u[p.labels.index((-3, -1))]-1/3) < 1e-13 and abs(u@shift-d) < 1e-13,
            "transverse interference")
    force = p.rhs(0, z)+1j*p.c*z
    require(abs(force[0]-2j*d) < 1e-13 and abs(force[side]+3*d) < 1e-13,
            "beat feedback")
    omitted = 1-abs(force[0])**2/(force.imag@force.imag)
    require(abs(omitted-.9) < 1e-12, "omitted squared forcing on the sideband leg")
    z[:] = 0
    z[[p.labels.index((-4, 0)), p.labels.index((-4, 2))]] = [1, 1j]
    u = p.source(z)
    require(abs(u@(p.inv*u)-19/1440) < 1e-13, "degenerate branch coefficient")


def measure(p, shifts, eta, polys):
    w = np.atleast_2d(shifts)@p.hopf.T
    mean = w.reshape(len(w), -1, p.width).mean(axis=2)
    require(np.max(abs(mean)) < 1e-15, "hidden Hopf drift")
    price = eta*w**2*p.weight
    obs = np.array([np.polynomial.polynomial.polyval(
        p.y, np.array(q.all_coeffs()[::-1], dtype=float)) for q in polys])
    return price.sum(axis=1), price@obs.T


def orbit_check(p, a, eta, polys):
    actual = brentq(lambda x: p.energy(p.orbit(x)[0])-a*a, .98*a, 1.02*a, xtol=1e-15)
    state, nu = p.orbit(actual)
    require(abs(p.energy(state)-a*a) < 1e-14, 'equal total energy')
    u = p.source(state)
    require(max(abs(u[:2])) < 1e-15, "no rigid torque")
    require(max(abs(p.rhs(0, state)-1j*nu*state)) < 1e-13, "all retained field equations")
    price, moment = measure(p, p.inv*u, eta, polys)
    jac = p.linearization(state, nu)
    ev, vectors = np.linalg.eig(jac)
    fastest = np.argmax(ev.real)
    # Opposite azimuthal parity cannot excite a rigid source at linear order.
    odd = np.array([abs(m) % 2 for _, m in p.labels[:p.n]], bool)
    odd = np.r_[odd, odd]
    require(np.max(abs(vectors[~odd, fastest])) < 1e-7, "odd growing perturbation")
    require(.00035 < ev[fastest].real < .00036, "linear instability of circulating state")
    return dict(modes=p.n, frequency_excess=compact(nu-4), pressure=compact(price[0]),
                scaled_energy=compact(p.energy(state)), growth=compact(ev[fastest].real),
                oscillation=compact(abs(ev[fastest].imag)), residual_below=1e-13,
                ratios=[compact(x) for x in moment[0]/price[0]])


def launch(p, a, eta, polys):
    times = np.linspace(0, 8*np.pi, 257)
    states = p.evolve(a, times)
    u = np.array([p.source(z) for z in states])
    shift = p.inv*u
    response = np.sum(u*shift, axis=1)/2
    energies = np.sum(abs(states)**2, axis=1)/2+response
    helicity = (abs(states)**2/p.c).sum(axis=1)
    require(max(abs(energies/energies[0]-1)) < 5e-10, "energy exchange")
    require(max(abs(helicity/helicity[0]-1)) < 5e-10, "signed curl invariant")
    require(np.max(abs(u[:, :2])) < 1e-14, "zero rigid sources")
    tone = shift[:, p.labels.index((-3, -1))]
    price, moment = measure(p, shift, eta, polys)
    peak = np.argmax(price)
    require(np.all(tone[16::32]*(-1.)**np.arange(8) > .00028), "renewal with reversal")
    leak = states.copy()
    leak[:, [0, p.labels.index((-3, 1))]] = 0
    fraction = np.sum(abs(leak)**2, axis=1)/(2*a*a)
    return dict(modes=p.n, peak=compact(price[peak]), final=compact(price[-1]),
                peak_ratios=[compact(x) for x in moment[peak]/price[peak]],
                peak_shift_share=compact(max(response)/a**2),
                final_other_field_share=compact(fraction[-1]),
                invariant_relative_error_below=5e-10), tone, price


def audit(rows, routes, field):
    eta = float(routes["distributed"]["stiffness"])/2
    require(routes["distributed"]["assumed_split_gain"] == 1, "split convention")
    scale = 1/(32*np.pi**2)
    budget = scale*float(field["field_energy"])
    a = np.sqrt(budget)
    cap = 4*eta*budget/15
    demand = float(sympify(routes["pressure"]["unrestricted_diagonal_lower"]).subs(Symbol("x"), 0))
    polys = readouts(rows)
    ratios = [integral(Poly(2-2*Y, Y)*p) for p in polys]
    require(ratios[2] == -R(4, 7), "wrong sign on the first lepton contrast")
    flow, orbits = [], []
    for level in [4, 6, 8]:
        p = Parent(level, extra=3)
        start_check(p)
        orbits.append(orbit_check(p, a, eta, polys))
        if level <= 6:
            entry, tone, price = launch(p, a, eta, polys)
            flow.append(entry)
            if level == 4:
                previous = tone, price
            else:
                for old, new in zip(previous, (tone, price)):
                    require(max(abs(old-new))/max(abs(new)) < 1e-7, "launch refinement")
    for key in ("pressure", "growth", "frequency_excess"):
        require(abs(orbits[-1][key]/orbits[-2][key]-1) < 3e-6, "orbit refinement")
    trace = dict(tau_over_pi=[i/32 for i in range(257)], tone=list(map(compact, tone)),
                 pressure=list(map(compact, price)))
    return dict(eta=eta, reference_field=float(field["field_energy"]), scaled_energy=budget,
                launch_amplitude=a, upper_at_reference=cap, round_lower=demand,
                conversion_needed_above=demand/cap, beat_ratios=list(map(str, ratios)),
                launch=flow, trace=trace, relative_equilibrium=orbits, attraction=False,
                phase_and_modes_selected=False, full_system_return_proved=False)
